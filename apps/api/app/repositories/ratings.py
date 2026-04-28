from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db_models import ClipRating


def upsert_rating(
    db: Session,
    *,
    session_id: UUID,
    clip_id: UUID,
    rating: str,
    listen_duration_ms: int,
) -> ClipRating:
    existing = db.scalar(
        select(ClipRating).where(
            ClipRating.session_id == session_id,
            ClipRating.clip_id == clip_id,
        )
    )
    if existing is None:
        existing = ClipRating(session_id=session_id, clip_id=clip_id)
    existing.rating = rating
    existing.listen_duration_ms = listen_duration_ms
    db.add(existing)
    db.commit()
    db.refresh(existing)
    return existing
