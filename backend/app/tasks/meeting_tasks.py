"""
The core async pipeline: uploaded file -> transcript -> embeddings ->
summary + action items -> notify user. Each stage updates Meeting.status so
the frontend can show live progress.
"""
import logging
import uuid

from app.core.database import SessionLocal
from app.models.enums import MeetingStatus
from app.models.meeting import Meeting
from app.models.summary import Summary
from app.models.task import Task
from app.models.transcript import Transcript
from app.models.user import User
from app.services.analytics_service import AnalyticsService
from app.services.email_service import EmailService
from app.services.rag_service import RagService
from app.services.storage_service import get_storage
from app.services.summarization_service import SummarizationService
from app.services.transcription_service import TranscriptionService
from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task(bind=True, max_retries=2)
def process_meeting(self, meeting_id: str):
    db = SessionLocal()
    try:
        meeting = db.query(Meeting).filter(Meeting.id == uuid.UUID(meeting_id)).first()
        if not meeting:
            logger.error("Meeting %s not found for processing", meeting_id)
            return

        storage = get_storage()

        # --- Transcription ---
        meeting.status = MeetingStatus.TRANSCRIBING
        db.commit()

        local_path = storage.url(meeting.file_path) if meeting.file_path else None
        transcription = TranscriptionService().transcribe(local_path)

        transcript = Transcript(
            meeting_id=meeting.id,
            full_text=transcription["full_text"],
            segments=transcription["segments"],
            language=transcription.get("language"),
            average_confidence=transcription.get("average_confidence"),
        )
        db.add(transcript)

        if transcription["segments"]:
            meeting.duration_seconds = transcription["segments"][-1]["end"]
        db.commit()

        # --- Embeddings for RAG chat ---
        RagService(db).index_transcript(meeting.id, transcription["segments"])

        # --- Summarization + action items ---
        meeting.status = MeetingStatus.SUMMARIZING
        db.commit()

        summarizer = SummarizationService()
        summary_data = summarizer.generate_summary(transcription["full_text"])
        summary = Summary(
            meeting_id=meeting.id,
            one_line_summary=summary_data.get("one_line_summary"),
            executive_summary=summary_data.get("executive_summary"),
            detailed_summary=summary_data.get("detailed_summary"),
            bullet_summary=summary_data.get("bullet_summary", []),
            key_decisions=summary_data.get("key_decisions", []),
            key_discussion_points=summary_data.get("key_discussion_points", []),
            risks=summary_data.get("risks", []),
            important_topics=summary_data.get("important_topics", []),
            sentiment=summary_data.get("sentiment"),
        )
        db.add(summary)

        action_items = summarizer.extract_action_items(transcription["full_text"])
        for item in action_items:
            db.add(Task(
                meeting_id=meeting.id,
                title=item.get("title", "Untitled task"),
                description=item.get("description"),
                owner_name=item.get("owner_name"),
                priority=item.get("priority", "medium"),
                deadline=item.get("deadline") or None,
            ))

        # --- Deduct AI credits ---
        owner = db.query(User).filter(User.id == meeting.owner_id).first()
        if owner and owner.ai_credits > 0:
            owner.ai_credits = max(0, owner.ai_credits - 10)

        meeting.status = MeetingStatus.COMPLETED
        db.commit()

        if owner:
            EmailService().send_meeting_ready_email(owner.email, owner.full_name, meeting.title, str(meeting.id))

    except Exception as exc:
        logger.exception("Meeting processing failed for %s", meeting_id)
        db.rollback()
        meeting = db.query(Meeting).filter(Meeting.id == uuid.UUID(meeting_id)).first()
        if meeting:
            meeting.status = MeetingStatus.FAILED
            meeting.error_message = str(exc)[:1000]
            db.commit()
        raise self.retry(exc=exc, countdown=30)
    finally:
        db.close()
