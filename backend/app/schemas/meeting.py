import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import MeetingSourceType, MeetingStatus
from app.schemas.participant import ParticipantRead


class MeetingCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    meeting_date: datetime
    notes: str | None = None
    tags: list[str] = []
    folder_id: uuid.UUID | None = None
    participant_names: list[str] = []


class MeetingUpdate(BaseModel):
    title: str | None = None
    notes: str | None = None
    tags: list[str] | None = None
    folder_id: uuid.UUID | None = None
    is_archived: bool | None = None
    is_favorite: bool | None = None


class MeetingRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    title: str
    notes: str | None
    tags: list[str]
    meeting_date: datetime
    duration_seconds: float | None
    source_type: MeetingSourceType
    status: MeetingStatus
    is_archived: bool
    is_favorite: bool
    is_shared: bool
    folder_id: uuid.UUID | None
    error_message: str | None
    created_at: datetime
    participants: list[ParticipantRead] = []


class MeetingListItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    title: str
    meeting_date: datetime
    duration_seconds: float | None
    status: MeetingStatus
    is_favorite: bool
    is_archived: bool
    tags: list[str]
    created_at: datetime


class MeetingShareResponse(BaseModel):
    share_token: str
    share_url: str
