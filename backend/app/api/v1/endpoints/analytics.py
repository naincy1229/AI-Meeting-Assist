import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.repositories.meeting_repository import MeetingRepository
from app.schemas.analytics import DashboardStats, MeetingAnalytics
from app.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/dashboard", response_model=DashboardStats)
def dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return AnalyticsService(db).dashboard_stats(user.id)


@router.get("/meetings/{meeting_id}", response_model=MeetingAnalytics)
def meeting_analytics(meeting_id: uuid.UUID, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    meeting = MeetingRepository(db).get_owned(meeting_id, user.id)
    if not meeting:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Meeting not found")
    return AnalyticsService(db).meeting_analytics(meeting)
