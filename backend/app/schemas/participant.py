import uuid

from pydantic import BaseModel, ConfigDict


class ParticipantCreate(BaseModel):
    name: str
    email: str | None = None


class ParticipantRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name: str
    email: str | None
    speaker_label: str | None
