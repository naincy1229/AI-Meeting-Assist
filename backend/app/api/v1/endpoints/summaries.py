import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.repositories.meeting_repository import MeetingRepository
from app.schemas.summary import SummaryRead
from app.services.export_service import ExportService

router = APIRouter(prefix="/meetings/{meeting_id}/summary", tags=["Summaries"])


def _get_meeting_or_404(meeting_id: uuid.UUID, db: Session, user: User):
    meeting = MeetingRepository(db).get_owned(meeting_id, user.id)
    if not meeting or not meeting.summary:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Summary not found")
    return meeting


@router.get("", response_model=SummaryRead)
def get_summary(meeting_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return _get_meeting_or_404(meeting_id, db, user).summary


@router.get("/export")
def export_summary(
    meeting_id: uuid.UUID,
    format: str = "pdf",
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    meeting = _get_meeting_or_404(meeting_id, db, user)
    s = meeting.summary
    sections = {
        "One-Line Summary": s.one_line_summary or "",
        "Executive Summary": s.executive_summary or "",
        "Detailed Summary": s.detailed_summary or "",
        "Key Decisions": "\n".join(f"- {d}" for d in s.key_decisions),
        "Key Discussion Points": "\n".join(f"- {d}" for d in s.key_discussion_points),
        "Risks": "\n".join(f"- {d}" for d in s.risks),
        "Important Topics": ", ".join(s.important_topics),
    }
    try:
        content, filename, content_type = ExportService().export(format, meeting.title, sections)
    except ValueError as e:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(e))

    return Response(
        content=content,
        media_type=content_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
