from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.models.schemas import FeedbackRequest, FeedbackResponse
from app.repositories import feedback as feedback_repository

router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.post("", response_model=FeedbackResponse)
def submit_feedback(
    request: FeedbackRequest,
    db: Session = Depends(get_session),
) -> FeedbackResponse:
    feedback = feedback_repository.save_feedback(
        db,
        session_id=request.session_id,
        accuracy_score=request.accuracy_score,
        learned_keywords=request.learned_keywords,
        wants_to_search=request.wants_to_search,
        test_length=request.test_length,
        free_text=request.free_text,
    )
    return FeedbackResponse(feedback_id=feedback.id)
