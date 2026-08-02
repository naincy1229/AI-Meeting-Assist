import uuid

from pydantic import BaseModel


class SpeakerStats(BaseModel):
    speaker: str
    speaking_seconds: float
    percentage: float
    questions_asked: int


class MeetingAnalytics(BaseModel):
    meeting_id: uuid.UUID
    duration_seconds: float
    speaker_stats: list[SpeakerStats]
    most_active_speaker: str | None
    topic_frequency: dict[str, int]
    sentiment_overall: str | None
    sentiment_score: float | None
    questions_asked_total: int
    action_items_count: int


class DashboardStats(BaseModel):
    total_meetings: int
    total_hours: float
    ai_credits_remaining: int
    pending_tasks: int
    overdue_tasks: int
    meetings_this_week: int
