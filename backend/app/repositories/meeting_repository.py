import uuid
from datetime import datetime

from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.models.meeting import Meeting
from app.models.participant import Participant
from app.models.enums import MeetingSourceType
from app.schemas.meeting import MeetingCreate, MeetingUpdate


class MeetingRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, owner_id: uuid.UUID, data: MeetingCreate, source_type: MeetingSourceType) -> Meeting:
        meeting = Meeting(
            title=data.title,
            notes=data.notes,
            tags=data.tags,
            meeting_date=data.meeting_date,
            folder_id=data.folder_id,
            owner_id=owner_id,
            source_type=source_type,
        )
        self.db.add(meeting)
        self.db.flush()

        for name in data.participant_names:
            self.db.add(Participant(name=name, meeting_id=meeting.id))

        self.db.commit()
        self.db.refresh(meeting)
        return meeting

    def get(self, meeting_id: uuid.UUID) -> Meeting | None:
        return self.db.query(Meeting).filter(Meeting.id == meeting_id).first()

    def get_owned(self, meeting_id: uuid.UUID, owner_id: uuid.UUID) -> Meeting | None:
        return (
            self.db.query(Meeting)
            .filter(Meeting.id == meeting_id, Meeting.owner_id == owner_id)
            .first()
        )

    def list_for_user(
        self,
        owner_id: uuid.UUID,
        skip: int = 0,
        limit: int = 20,
        folder_id: uuid.UUID | None = None,
        is_archived: bool | None = None,
        is_favorite: bool | None = None,
        keyword: str | None = None,
        tag: str | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
    ) -> list[Meeting]:
        query = self.db.query(Meeting).filter(Meeting.owner_id == owner_id)

        if folder_id is not None:
            query = query.filter(Meeting.folder_id == folder_id)
        if is_archived is not None:
            query = query.filter(Meeting.is_archived == is_archived)
        if is_favorite is not None:
            query = query.filter(Meeting.is_favorite == is_favorite)
        if keyword:
            like = f"%{keyword}%"
            query = query.filter(or_(Meeting.title.ilike(like), Meeting.notes.ilike(like)))
        if tag:
            query = query.filter(Meeting.tags.contains([tag]))
        if date_from:
            query = query.filter(Meeting.meeting_date >= date_from)
        if date_to:
            query = query.filter(Meeting.meeting_date <= date_to)

        return query.order_by(Meeting.meeting_date.desc()).offset(skip).limit(limit).all()

    def count_for_user(self, owner_id: uuid.UUID) -> int:
        return self.db.query(Meeting).filter(Meeting.owner_id == owner_id).count()

    def update(self, meeting: Meeting, data: MeetingUpdate) -> Meeting:
        for key, value in data.model_dump(exclude_unset=True).items():
            setattr(meeting, key, value)
        self.db.commit()
        self.db.refresh(meeting)
        return meeting

    def delete(self, meeting: Meeting) -> None:
        self.db.delete(meeting)
        self.db.commit()
