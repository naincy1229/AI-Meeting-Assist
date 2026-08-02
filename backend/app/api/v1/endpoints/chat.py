from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.repositories.meeting_repository import MeetingRepository
from app.schemas.chat import (
    ChatMessageRequest,
    ChatMessageResponse,
    FollowUpEmailRequest,
    FollowUpEmailResponse,
)
from app.services.email_generator_service import EmailGeneratorService
from app.services.rag_service import RagService

router = APIRouter(tags=["Chat & Follow-up"])


@router.post("/chat", response_model=ChatMessageResponse)
def chat_with_meeting(data: ChatMessageRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    meeting = MeetingRepository(db).get_owned(data.meeting_id, user.id)
    if not meeting or not meeting.transcript:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Meeting or transcript not found")

    result = RagService(db).query(data.meeting_id, data.question)
    return ChatMessageResponse(**result)


@router.post("/follow-up-email", response_model=FollowUpEmailResponse)
def generate_follow_up_email(data: FollowUpEmailRequest, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    meeting = MeetingRepository(db).get_owned(data.meeting_id, user.id)
    if not meeting or not meeting.summary:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Meeting or summary not found")

    tasks_payload = [
        {"title": t.title, "owner_name": t.owner_name, "deadline": t.deadline.isoformat() if t.deadline else None}
        for t in meeting.tasks
    ]
    result = EmailGeneratorService().generate(
        meeting_title=meeting.title,
        executive_summary=meeting.summary.executive_summary or "",
        key_decisions=meeting.summary.key_decisions,
        tasks=tasks_payload,
        tone=data.tone,
        recipient_name=data.recipient_name,
    )
    return FollowUpEmailResponse(**result)
