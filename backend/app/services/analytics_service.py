"""
Derives meeting-level and dashboard-level analytics from transcript segments,
tasks, and summaries. Kept as pure functions over already-fetched data so
it's trivially unit-testable without touching the DB.
"""
import re
import uuid
from collections import Counter, defaultdict
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.models.meeting import Meeting
from app.models.task import Task
from app.models.enums import TaskStatus
from app.schemas.analytics import DashboardStats, MeetingAnalytics, SpeakerStats

QUESTION_PATTERN = re.compile(r"\?\s*$")


class AnalyticsService:
    def __init__(self, db: Session):
        self.db = db

    def meeting_analytics(self, meeting: Meeting) -> MeetingAnalytics:
        segments = meeting.transcript.segments if meeting.transcript else []
        speaker_time: dict[str, float] = defaultdict(float)
        speaker_questions: dict[str, int] = defaultdict(int)
        topic_counter: Counter = Counter()

        for seg in segments:
            duration = max(0.0, seg.get("end", 0) - seg.get("start", 0))
            speaker_time[seg.get("speaker", "UNKNOWN")] += duration
            if QUESTION_PATTERN.search(seg.get("text", "").strip()):
                speaker_questions[seg.get("speaker", "UNKNOWN")] += 1

        total_time = sum(speaker_time.values()) or 1.0
        speaker_stats = [
            SpeakerStats(
                speaker=speaker,
                speaking_seconds=round(seconds, 1),
                percentage=round((seconds / total_time) * 100, 1),
                questions_asked=speaker_questions.get(speaker, 0),
            )
            for speaker, seconds in speaker_time.items()
        ]
        speaker_stats.sort(key=lambda s: s.speaking_seconds, reverse=True)

        if meeting.summary and meeting.summary.important_topics:
            for topic in meeting.summary.important_topics:
                topic_counter[topic] += 1

        return MeetingAnalytics(
            meeting_id=meeting.id,
            duration_seconds=meeting.duration_seconds or total_time,
            speaker_stats=speaker_stats,
            most_active_speaker=speaker_stats[0].speaker if speaker_stats else None,
            topic_frequency=dict(topic_counter),
            sentiment_overall=(meeting.summary.sentiment or {}).get("overall") if meeting.summary else None,
            sentiment_score=(meeting.summary.sentiment or {}).get("score") if meeting.summary else None,
            questions_asked_total=sum(speaker_questions.values()),
            action_items_count=len(meeting.tasks),
        )

    def dashboard_stats(self, user_id: uuid.UUID) -> DashboardStats:
        meetings = self.db.query(Meeting).filter(Meeting.owner_id == user_id).all()
        total_hours = sum((m.duration_seconds or 0) for m in meetings) / 3600

        week_ago = datetime.utcnow() - timedelta(days=7)
        meetings_this_week = sum(1 for m in meetings if m.meeting_date and m.meeting_date.replace(tzinfo=None) >= week_ago)

        meeting_ids = [m.id for m in meetings]
        tasks = self.db.query(Task).filter(Task.meeting_id.in_(meeting_ids)).all() if meeting_ids else []
        pending = sum(1 for t in tasks if t.status != TaskStatus.DONE)
        overdue = sum(
            1 for t in tasks
            if t.status != TaskStatus.DONE and t.deadline and t.deadline.replace(tzinfo=None) < datetime.utcnow()
        )

        from app.models.user import User
        user = self.db.query(User).filter(User.id == user_id).first()

        return DashboardStats(
            total_meetings=len(meetings),
            total_hours=round(total_hours, 1),
            ai_credits_remaining=user.ai_credits if user else 0,
            pending_tasks=pending,
            overdue_tasks=overdue,
            meetings_this_week=meetings_this_week,
        )
