from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.models.schemas import TasteProfileResponse
from app.repositories import profiles as profile_repository

router = APIRouter(prefix="/results", tags=["results"])


@router.get("/{share_token}", response_model=TasteProfileResponse)
def get_result(share_token: str, db: Session = Depends(get_session)) -> TasteProfileResponse:
    result = profile_repository.get_profile_by_share_token(db, share_token)
    if result is None:
        raise HTTPException(status_code=404, detail="Result not found")
    session, profile = result
    return TasteProfileResponse(
        session_id=session.id,
        share_token=session.share_token,
        summary_text=profile.summary_text,
        top_traits=profile.top_traits,
        avoid_traits=profile.avoid_traits,
        search_keywords_ko=profile.search_keywords_ko,
        search_keywords_en=profile.search_keywords_en,
        map_points_json=profile.map_points_json,
        recommendation_groups_json=profile.recommendation_groups_json,
    )
