from collections import Counter

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.core.database import get_db
from app.models.comment import Comment, ModerationResult, SyncHistory
from app.schemas.moderation import (
    CommentItem,
    StatsResponse,
    SyncHistoryItem,
    SyncResponse,
)
from app.services.sync_service import run_manual_sync

router = APIRouter(prefix="/api", tags=["moderation"])


@router.get("/health")
def api_health() -> dict[str, str]:
    return {"status": "ok", "app": settings.app_name}


@router.post("/sync", response_model=SyncResponse)
def trigger_sync(db: Session = Depends(get_db)) -> SyncResponse:
    result = run_manual_sync(db)
    return SyncResponse(**result)


@router.get("/comments", response_model=list[CommentItem])
def list_comments(
    status: str | None = Query(default=None, description="Filter by allow or review"),
    source: str | None = Query(default=None, description="Filter by rules, ml, or llm"),
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
) -> list[Comment]:
    query = (
        db.query(Comment)
        .options(joinedload(Comment.moderation_result))
        .order_by(Comment.published_at.desc())
    )

    if status or source:
        query = query.join(Comment.moderation_result)
        if status:
            query = query.filter(ModerationResult.moderation_status == status)
        if source:
            query = query.filter(ModerationResult.detection_source == source)

    return query.limit(limit).all()


@router.get("/stats", response_model=StatsResponse)
def get_stats(db: Session = Depends(get_db)) -> StatsResponse:
    results = db.query(ModerationResult).all()
    total = len(results)
    allow_count = sum(1 for r in results if r.moderation_status == "allow")
    review_count = sum(1 for r in results if r.moderation_status == "review")

    source_counter = Counter(r.detection_source for r in results)
    label_counter: Counter[str] = Counter()
    for r in results:
        for lbl in r.labels or []:
            label_counter[lbl] += 1

    return StatsResponse(
        total_comments=total,
        allow_count=allow_count,
        review_count=review_count,
        source_breakdown=dict(source_counter),
        label_counts=dict(label_counter),
    )


@router.get("/sync/history", response_model=list[SyncHistoryItem])
def get_sync_history(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[SyncHistory]:
    return (
        db.query(SyncHistory)
        .order_by(SyncHistory.started_at.desc())
        .limit(limit)
        .all()
    )
