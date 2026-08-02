import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class SummaryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    meeting_id: uuid.UUID
    one_line_summary: str | None
    executive_summary: str | None
    detailed_summary: str | None
    bullet_summary: list[str]
    key_decisions: list[str]
    key_discussion_points: list[str]
    risks: list[str]
    important_topics: list[str]
    sentiment: dict | None
    created_at: datetime
    updated_at: datetime
