from uuid import UUID

from sqlalchemy.orm import Session

from app.db_models import SessionFeedback


def save_feedback(
    db: Session,
    *,
    session_id: UUID,
    accuracy_score: int | None,
    learned_keywords: bool | None,
    wants_to_search: bool | None,
    test_length: str | None,
    free_text: str | None,
) -> SessionFeedback:
    feedback = SessionFeedback(
        session_id=session_id,
        accuracy_score=accuracy_score,
        learned_keywords=learned_keywords,
        wants_to_search=wants_to_search,
        test_length=test_length,
        free_text=free_text,
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    return feedback
