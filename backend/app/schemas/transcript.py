import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class TranscriptSegment(BaseModel):
    speaker: str
    start: float
    end: float
    text: str
    confidence: float | None = None


class TranscriptRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    meeting_id: uuid.UUID
    full_text: str
    segments: list[dict]
    language: str | None
    average_confidence: float | None
    created_at: datetime


class TranscriptExportFormat(BaseModel):
    format: str = "txt"  # txt | pdf | docx | md | json
