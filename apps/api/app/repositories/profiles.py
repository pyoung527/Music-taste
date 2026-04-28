from sqlalchemy.orm import Session

from app.db_models import TasteProfile, TasteSession


def save_profile(
    db: Session,
    session: TasteSession,
    profile_data: dict,
    share_token: str,
) -> TasteProfile:
    session.status = "completed"
    session.share_token = share_token
    session.result_json = profile_data
    profile = session.profile or TasteProfile(session_id=session.id)
    profile.summary_text = profile_data["summary_text"]
    profile.top_traits = profile_data["top_traits"]
    profile.avoid_traits = profile_data["avoid_traits"]
    profile.search_keywords_ko = profile_data["search_keywords_ko"]
    profile.search_keywords_en = profile_data["search_keywords_en"]
    profile.map_points_json = profile_data["map_points_json"]
    profile.recommendation_groups_json = profile_data["recommendation_groups_json"]
    db.add(session)
    db.add(profile)
    db.commit()
    db.refresh(session)
    db.refresh(profile)
    return profile


def get_profile_by_share_token(db: Session, share_token: str) -> tuple[TasteSession, TasteProfile] | None:
    session = db.query(TasteSession).filter(TasteSession.share_token == share_token).one_or_none()
    if session is None or session.profile is None:
        return None
    return session, session.profile
