from datetime import datetime
from typing import Any

from pydantic import BaseModel


class ModerationResultSchema(BaseModel):
    labels: list[str]
    scores: dict[str, float]
    moderation_status: str
    detection_source: str
    explanation: str | None = None
    created_at: datetime


class CommentItem(BaseModel):
    id: int
    youtube_comment_id: str
    author: str
    text: str
    video_id: str
    published_at: datetime
    fetched_at: datetime
    moderation_result: ModerationResultSchema | None = None


class SyncResponse(BaseModel):
    sync_id: int
    fetched_count: int
    processed_count: int
    skipped_count: int
    status: str
    error_message: str | None = None


class SyncHistoryItem(BaseModel):
    id: int
    started_at: datetime
    completed_at: datetime | None = None
    fetched_count: int
    processed_count: int
    status: str
    error_message: str | None = None


class StatsResponse(BaseModel):
    total_comments: int
    allow_count: int
    review_count: int
    source_breakdown: dict[str, int]
    label_counts: dict[str, int]
    raw_summary: dict[str, Any] | None = None
