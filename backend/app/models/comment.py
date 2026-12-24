from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Comment(Base):
    """YouTube comment stored for moderation."""

    __tablename__ = "comments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    youtube_comment_id: Mapped[str] = mapped_column(
        String(128), unique=True, nullable=False, index=True
    )
    author: Mapped[str] = mapped_column(String(255), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    video_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    published_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    fetched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    moderation_result: Mapped["ModerationResult | None"] = relationship(
        back_populates="comment", uselist=False, cascade="all, delete-orphan"
    )


class ModerationResult(Base):
    """Moderation decision and scores for a comment."""

    __tablename__ = "moderation_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    comment_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("comments.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    labels: Mapped[list[str]] = mapped_column(JSONB, default=list, nullable=False)
    scores: Mapped[dict[str, float]] = mapped_column(JSONB, default=dict, nullable=False)
    moderation_status: Mapped[str] = mapped_column(
        String(32), nullable=False, index=True
    )  # allow / review
    detection_source: Mapped[str] = mapped_column(
        String(32), nullable=False, index=True
    )  # rules / ml / llm
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )

    comment: Mapped[Comment] = relationship(back_populates="moderation_result")


class SyncHistory(Base):
    """Record of each manual YouTube comment sync run."""

    __tablename__ = "sync_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, nullable=False
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    fetched_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    processed_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    status: Mapped[str] = mapped_column(String(32), nullable=False)  # success / failed
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
