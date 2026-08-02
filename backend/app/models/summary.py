import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Text
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Summary(Base):
    __tablename__ = "summaries"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    meeting_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("meetings.id", ondelete="CASCADE"), unique=True)

    one_line_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    executive_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    detailed_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    bullet_summary: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list)

    key_decisions: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list)
    key_discussion_points: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list)
    risks: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list)
    important_topics: Mapped[list[str]] = mapped_column(ARRAY(Text), default=list)

    sentiment: Mapped[dict | None] = mapped_column(JSONB, nullable=True)  # {overall, score, breakdown}

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)

    meeting: Mapped["Meeting"] = relationship(back_populates="summary")
