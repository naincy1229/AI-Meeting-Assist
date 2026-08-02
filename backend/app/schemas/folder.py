import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class FolderCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    color: str = "#6366f1"


class FolderUpdate(BaseModel):
    name: str | None = None
    color: str | None = None


class FolderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name: str
    color: str
    created_at: datetime
    meeting_count: int = 0
