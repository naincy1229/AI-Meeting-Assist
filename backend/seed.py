"""
Seeds the database with a demo admin user, a demo regular user, a folder,
and a sample completed meeting with transcript/summary/tasks — so the
frontend has real data to render immediately after `docker compose up`.

Run with: python seed.py
"""
import uuid
from datetime import datetime, timedelta

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.db.base import Base
from app.core.database import engine
from app.models.enums import MeetingSourceType, MeetingStatus, TaskPriority, TaskStatus, UserRole
from app.models.folder import Folder
from app.models.meeting import Meeting
from app.models.summary import Summary
from app.models.task import Task
from app.models.transcript import Transcript
from app.models.user import User


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(User).filter(User.email == "admin@demo.com").first():
            print("Seed data already exists, skipping.")
            return

        admin = User(
            id=uuid.uuid4(), full_name="Admin User", email="admin@demo.com",
            hashed_password=hash_password("Admin@12345"), role=UserRole.ADMIN,
            is_active=True, is_email_verified=True, ai_credits=10000,
        )
        demo_user = User(
            id=uuid.uuid4(), full_name="Naincy Demo", email="demo@demo.com",
            hashed_password=hash_password("Demo@12345"), role=UserRole.USER,
            is_active=True, is_email_verified=True, ai_credits=300,
        )
        db.add_all([admin, demo_user])
        db.flush()

        folder = Folder(name="Product Team", color="#6366f1", owner_id=demo_user.id)
        db.add(folder)
        db.flush()

        meeting = Meeting(
            title="Q3 Product Roadmap Sync",
            notes="Quarterly planning discussion",
            tags=["roadmap", "product", "q3"],
            meeting_date=datetime.utcnow() - timedelta(days=2),
            duration_seconds=1830,
            source_type=MeetingSourceType.AUDIO_UPLOAD,
            status=MeetingStatus.COMPLETED,
            owner_id=demo_user.id,
            folder_id=folder.id,
        )
        db.add(meeting)
        db.flush()

        transcript = Transcript(
            meeting_id=meeting.id,
            full_text="Rahul: Let's review the Q3 roadmap. Priya: I think we should prioritize the mobile app redesign. Rahul: Agreed, let's allocate budget for that.",
            segments=[
                {"speaker": "SPEAKER_00", "start": 0.0, "end": 4.2, "text": "Let's review the Q3 roadmap.", "confidence": 0.95},
                {"speaker": "SPEAKER_01", "start": 4.5, "end": 9.1, "text": "I think we should prioritize the mobile app redesign.", "confidence": 0.93},
                {"speaker": "SPEAKER_00", "start": 9.4, "end": 13.0, "text": "Agreed, let's allocate budget for that.", "confidence": 0.96},
            ],
            language="en",
            average_confidence=0.947,
        )
        db.add(transcript)

        summary = Summary(
            meeting_id=meeting.id,
            one_line_summary="Team agreed to prioritize mobile app redesign for Q3 with dedicated budget.",
            executive_summary="The team reviewed the Q3 roadmap and decided to prioritize the mobile app redesign, allocating dedicated budget for the initiative.",
            detailed_summary="During the sync, Rahul opened discussion on the Q3 roadmap. Priya proposed prioritizing the mobile app redesign given user feedback trends. Rahul agreed and committed to allocating budget in the next planning cycle.",
            bullet_summary=["Reviewed Q3 roadmap", "Mobile app redesign prioritized", "Budget allocation agreed"],
            key_decisions=["Prioritize mobile app redesign in Q3", "Allocate dedicated budget"],
            key_discussion_points=["Current roadmap priorities", "User feedback trends favoring mobile"],
            risks=["Budget allocation pending finance approval"],
            important_topics=["roadmap", "mobile redesign", "budget"],
            sentiment={"overall": "positive", "score": 0.6, "breakdown": "Constructive, agreement-oriented discussion"},
        )
        db.add(summary)

        db.add(Task(
            meeting_id=meeting.id, title="Allocate Q3 budget for mobile redesign",
            description="Finance to confirm budget allocation", owner_name="Rahul",
            priority=TaskPriority.HIGH, status=TaskStatus.TODO,
            deadline=datetime.utcnow() + timedelta(days=7),
        ))
        db.add(Task(
            meeting_id=meeting.id, title="Draft mobile redesign scope doc",
            description="Initial scope and wireframes", owner_name="Priya",
            priority=TaskPriority.MEDIUM, status=TaskStatus.IN_PROGRESS,
            deadline=datetime.utcnow() + timedelta(days=14),
        ))

        db.commit()
        print("Seed complete.")
        print("Admin login: admin@demo.com / Admin@12345")
        print("Demo user login: demo@demo.com / Demo@12345")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
