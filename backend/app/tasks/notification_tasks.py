"""
Periodic Celery Beat tasks: pending/overdue task reminders and upcoming
meeting notifications, both persisted as Notification rows and emailed.
"""
import logging
from datetime import datetime, timedelta

from app.core.database import SessionLocal
from app.models.enums import NotificationType, TaskStatus
from app.models.meeting import Meeting
from app.models.notification import Notification
from app.models.task import Task
from app.models.user import User
from app.services.email_service import EmailService
from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task
def check_task_reminders():
    db = SessionLocal()
    email_service = EmailService()
    try:
        now = datetime.utcnow()
        soon = now + timedelta(hours=24)

        pending_tasks = (
            db.query(Task)
            .filter(Task.status != TaskStatus.DONE, Task.deadline.isnot(None))
            .all()
        )

        for task in pending_tasks:
            deadline_naive = task.deadline.replace(tzinfo=None)
            overdue = deadline_naive < now
            due_soon = now <= deadline_naive <= soon

            if not (overdue or due_soon):
                continue

            meeting = db.query(Meeting).filter(Meeting.id == task.meeting_id).first()
            if not meeting:
                continue
            owner = db.query(User).filter(User.id == meeting.owner_id).first()
            if not owner:
                continue

            notif_type = NotificationType.OVERDUE_TASK if overdue else NotificationType.PENDING_TASK
            db.add(Notification(
                user_id=owner.id,
                type=notif_type,
                title="Task overdue" if overdue else "Task due soon",
                message=f"'{task.title}' from meeting '{meeting.title}'",
                related_meeting_id=meeting.id,
            ))
            email_service.send_task_reminder_email(
                owner.email, owner.full_name, task.title, task.deadline.isoformat(), overdue
            )
        db.commit()
    except Exception:
        logger.exception("check_task_reminders failed")
        db.rollback()
    finally:
        db.close()


@celery_app.task
def check_upcoming_meetings():
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        soon = now + timedelta(hours=1)

        upcoming = (
            db.query(Meeting)
            .filter(Meeting.meeting_date >= now, Meeting.meeting_date <= soon)
            .all()
        )

        for meeting in upcoming:
            db.add(Notification(
                user_id=meeting.owner_id,
                type=NotificationType.UPCOMING_MEETING,
                title="Upcoming meeting",
                message=f"'{meeting.title}' starts within the hour",
                related_meeting_id=meeting.id,
            ))
        db.commit()
    except Exception:
        logger.exception("check_upcoming_meetings failed")
        db.rollback()
    finally:
        db.close()
