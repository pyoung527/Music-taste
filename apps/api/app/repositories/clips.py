from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db_models import AudioClip


def list_audio_clips(db: Session) -> list[AudioClip]:
    return list(db.scalars(select(AudioClip).order_by(AudioClip.created_at, AudioClip.id)).all())


def get_clip(db: Session, clip_id: UUID) -> AudioClip | None:
    return db.get(AudioClip, clip_id)


def get_clips_by_ids(db: Session, clip_ids: list[UUID]) -> list[AudioClip]:
    if not clip_ids:
        return []
    clips = list(db.scalars(select(AudioClip).where(AudioClip.id.in_(clip_ids))).all())
    by_id = {clip.id: clip for clip in clips}
    return [by_id[clip_id] for clip_id in clip_ids if clip_id in by_id]
