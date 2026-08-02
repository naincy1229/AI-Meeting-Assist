import uuid

from pydantic import BaseModel


class ChatMessageRequest(BaseModel):
    meeting_id: uuid.UUID
    question: str


class ChatSource(BaseModel):
    chunk_text: str
    start_time: float | None = None
    end_time: float | None = None
    relevance_score: float


class ChatMessageResponse(BaseModel):
    answer: str
    sources: list[ChatSource]


class FollowUpEmailRequest(BaseModel):
    meeting_id: uuid.UUID
    tone: str = "professional"  # professional | friendly | client | manager | team
    recipient_name: str | None = None


class FollowUpEmailResponse(BaseModel):
    subject: str
    body: str
