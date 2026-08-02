import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.repositories.meeting_repository import MeetingRepository
from app.schemas.transcript import TranscriptRead
from app.services.export_service import ExportService

router = APIRouter(prefix="/meetings/{meeting_id}/transcript", tags=["Transcripts"])


def _get_meeting_or_404(meeting_id: uuid.UUID, db: Session, user: User):
    meeting = MeetingRepository(db).get_owned(meeting_id, user.id)
    if not meeting or not meeting.transcript:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Transcript not found")
    return meeting


@router.get("", response_model=TranscriptRead)
def get_transcript(meeting_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    meeting = _get_meeting_or_404(meeting_id, db, user)
    return meeting.transcript


@router.get("/export")
def export_transcript(
    meeting_id: uuid.UUID,
    format: str = "txt",
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    meeting = _get_meeting_or_404(meeting_id, db, user)
    sections = {"Transcript": meeting.transcript.full_text}

    try:
        content, filename, content_type = ExportService().export(format, meeting.title, sections)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))

    return Response(
        content=content,
        media_type=content_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
