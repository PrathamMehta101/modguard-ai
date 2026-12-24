from datetime import datetime, timezone
from typing import Any

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.comment import Comment, ModerationResult, SyncHistory
from app.services.moderation_service import moderate_comment
from app.services.youtube_service import fetch_channel_comments


def run_manual_sync(db: Session) -> dict[str, Any]:
    """Fetch public YouTube comments, deduplicate, moderate, and persist results."""
    sync_record = SyncHistory(
        started_at=datetime.now(timezone.utc),
        fetched_count=0,
        processed_count=0,
        status="running",
    )
    db.add(sync_record)
    db.commit()
    db.refresh(sync_record)

    fetched_count = 0
    processed_count = 0
    skipped_count = 0

    try:
        raw_comments = fetch_channel_comments()
        fetched_count = len(raw_comments)

        for item in raw_comments:
            yt_id = item["youtube_comment_id"]
            exists = db.query(Comment.id).filter(Comment.youtube_comment_id == yt_id).first()
            if exists:
                skipped_count += 1
                continue

            mod_output = moderate_comment(item["text"])

            comment = Comment(
                youtube_comment_id=yt_id,
                author=item["author"],
                text=item["text"],
                video_id=item["video_id"],
                published_at=item["published_at"],
            )
            mod_result = ModerationResult(
                labels=mod_output["labels"],
                scores=mod_output["scores"],
                moderation_status=mod_output["moderation_status"],
                detection_source=mod_output["detection_source"],
                explanation=mod_output["explanation"],
            )
            comment.moderation_result = mod_result

            try:
                db.add(comment)
                db.commit()
                processed_count += 1
            except IntegrityError:
                db.rollback()
                skipped_count += 1

        sync_record.fetched_count = fetched_count
        sync_record.processed_count = processed_count
        sync_record.status = "success"
        sync_record.completed_at = datetime.now(timezone.utc)
        db.commit()

        return {
            "sync_id": sync_record.id,
            "fetched_count": fetched_count,
            "processed_count": processed_count,
            "skipped_count": skipped_count,
            "status": "success",
            "error_message": None,
        }
    except Exception as exc:
        db.rollback()
        sync_record.fetched_count = fetched_count
        sync_record.processed_count = processed_count
        sync_record.status = "failed"
        sync_record.error_message = str(exc)
        sync_record.completed_at = datetime.now(timezone.utc)
        db.commit()

        return {
            "sync_id": sync_record.id,
            "fetched_count": fetched_count,
            "processed_count": processed_count,
            "skipped_count": skipped_count,
            "status": "failed",
            "error_message": str(exc),
        }
