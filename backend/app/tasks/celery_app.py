"""
Celery application instance. Meeting processing (transcription, summarization,
embedding) runs async here so upload endpoints return immediately and the
frontend polls/streams status updates instead of blocking on a long request.
"""
from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "ai_meeting_assistant",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks.meeting_tasks", "app.tasks.notification_tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
)

celery_app.conf.beat_schedule = {
    "check-task-reminders-every-hour": {
        "task": "app.tasks.notification_tasks.check_task_reminders",
        "schedule": 3600.0,
    },
    "check-upcoming-meetings-every-30-min": {
        "task": "app.tasks.notification_tasks.check_upcoming_meetings",
        "schedule": 1800.0,
    },
}
