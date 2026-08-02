from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.repositories.meeting_repository import MeetingRepository
from app.schemas.meeting import MeetingListItem

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("", response_model=list[MeetingListItem])
def search_meetings(
    keyword: str | None = None,
    speaker: str | None = None,
    date_from: datetime | None = None,
    date_to: datetime | None = None,
    topic: str | None = None,
    tag: str | None = None,
    folder_id: str | None = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """
    Full search across keyword (title/notes), tag, folder, and date range at the
    DB layer. Speaker and topic filters additionally narrow results by scanning
    transcript segments / summary topics, since those live in JSONB/array columns.
    """
    repo = MeetingRepository(db)
    results = repo.list_for_user(
        owner_id=user.id, skip=skip, limit=limit, folder_id=folder_id,
        keyword=keyword, tag=tag, date_from=date_from, date_to=date_to,
    )

    if speaker:
        results = [
            m for m in results
            if m.transcript and any(seg.get("speaker") == speaker for seg in m.transcript.segments)
        ]
    if topic:
        results = [
            m for m in results
            if m.summary and topic.lower() in [t.lower() for t in m.summary.important_topics]
        ]
    return results
