import uuid
from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Transcript(Base):
    """
    Stores the full transcript. `segments` holds the structured, timestamped,
    speaker-attributed data (list of {speaker, start, end, text, confidence}),
    while `full_text` is a flattened plain-text version for quick display/export.
    """
    __tablename__ = "transcripts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    meeting_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("meetings.id", ondelete="CASCADE"), unique=True)

    full_text: Mapped[str] = mapped_column(Text, nullable=False, default="")
    segments: Mapped[list[dict]] = mapped_column(JSONB, default=list)
    language: Mapped[str | None] = mapped_column(nullable=True)
    average_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)

    meeting: Mapped["Meeting"] = relationship(back_populates="transcript")
