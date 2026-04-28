from uuid import UUID

from sqlalchemy.orm import Session

from app.db_models import TasteSession


def create_session(db: Session, clip_queue: list[UUID]) -> TasteSession:
    session = TasteSession(clip_queue=clip_queue, current_index=0, status="started")
    db.add(session)
    db.commit()
    db.refresh(session)
    return session


def get_session(db: Session, session_id: UUID) -> TasteSession | None:
    return db.get(TasteSession, session_id)


def advance_session(db: Session, session: TasteSession, current_index: int) -> TasteSession:
    session.current_index = current_index
    db.add(session)
    db.commit()
    db.refresh(session)
    return session
