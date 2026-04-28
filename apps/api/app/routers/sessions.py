import secrets
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.db import get_session
from app.models.schemas import (
    ClipForTest,
    CompleteSessionResponse,
    CreateSessionResponse,
    RatingRequest,
    RatingResponse,
    RatingValue,
    SessionStateResponse,
)
from app.repositories import clips as clip_repository
from app.repositories import profiles as profile_repository
from app.repositories import ratings as rating_repository
from app.repositories import sessions as session_repository
from app.services.clip_selection import SelectableClip, select_clip_queue
from app.services.taste_analysis import ClipSignal, RatedClip, analyze_taste

router = APIRouter(prefix="/sessions", tags=["sessions"])
settings = get_settings()


@router.post("", response_model=CreateSessionResponse)
def create_session(db: Session = Depends(get_session)) -> CreateSessionResponse:
    clips = clip_repository.list_audio_clips(db)
    queue = select_clip_queue(
        [
            SelectableClip(
                id=clip.id,
                genre_tags=clip.genre_tags,
                mood_tags=clip.mood_tags,
                texture_tags=clip.texture_tags,
            )
            for clip in clips
        ],
        count=settings.session_clip_count,
    )
    session = session_repository.create_session(db, queue)
    return CreateSessionResponse(session_id=session.id, clip_count=len(session.clip_queue))


@router.get("/{session_id}", response_model=SessionStateResponse)
def get_session_state(session_id: UUID, db: Session = Depends(get_session)) -> SessionStateResponse:
    session = _load_session(db, session_id)
    return _session_state(db, session)


@router.post("/{session_id}/ratings", response_model=RatingResponse)
def rate_clip(
    session_id: UUID,
    request: RatingRequest,
    db: Session = Depends(get_session),
) -> RatingResponse:
    session = _load_session(db, session_id)
    if session.status != "started":
        raise HTTPException(status_code=400, detail="Session is not active")
    if request.clip_id not in session.clip_queue:
        raise HTTPException(status_code=400, detail="Clip is not in this session queue")

    rating_repository.upsert_rating(
        db,
        session_id=session.id,
        clip_id=request.clip_id,
        rating=request.rating.value,
        listen_duration_ms=request.listen_duration_ms,
    )
    current_position = session.clip_queue.index(request.clip_id)
    next_index = max(session.current_index, current_position + 1)
    session = session_repository.advance_session(db, session, min(next_index, len(session.clip_queue)))
    state = _session_state(db, session)
    return RatingResponse(
        current_index=state.current_index,
        clip_count=state.clip_count,
        completed=state.current_index >= state.clip_count,
        next_clip=state.next_clip,
    )


@router.post("/{session_id}/complete", response_model=CompleteSessionResponse)
def complete_session(session_id: UUID, db: Session = Depends(get_session)) -> CompleteSessionResponse:
    session = _load_session(db, session_id)
    total_ratings = len(session.ratings)
    non_skip_ratings = sum(1 for rating in session.ratings if rating.rating != RatingValue.SKIP.value)
    if total_ratings < settings.min_total_ratings and non_skip_ratings < settings.min_non_skip_ratings:
        raise HTTPException(status_code=400, detail="Not enough ratings to complete this session")

    rated_clips = []
    for rating in session.ratings:
        clip = getattr(rating, "clip", None) or clip_repository.get_clip(db, rating.clip_id)
        if clip is None:
            continue
        rated_clips.append(
            RatedClip(
                clip=ClipSignal(
                    id=clip.id,
                    title=clip.title,
                    energy=_float_or_none(clip.energy),
                    valence=_float_or_none(clip.valence),
                    danceability=_float_or_none(clip.danceability),
                    acousticness=_float_or_none(clip.acousticness),
                    electronicness=_float_or_none(clip.electronicness),
                    organicness=_float_or_none(clip.organicness),
                    genre_tags=clip.genre_tags,
                    mood_tags=clip.mood_tags,
                    texture_tags=clip.texture_tags,
                    instrument_tags=clip.instrument_tags,
                    map_x=_float_or_none(clip.map_x),
                    map_y=_float_or_none(clip.map_y),
                ),
                rating=RatingValue(rating.rating),
            )
        )

    share_token = session.share_token or secrets.token_urlsafe(16)
    profile_repository.save_profile(db, session, analyze_taste(rated_clips), share_token)
    return CompleteSessionResponse(session_id=session.id, share_token=share_token)


def _load_session(db: Session, session_id: UUID):
    session = session_repository.get_session(db, session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")
    return session


def _session_state(db: Session, session) -> SessionStateResponse:
    next_clip = None
    if session.current_index < len(session.clip_queue):
        clip = clip_repository.get_clip(db, session.clip_queue[session.current_index])
        if clip is not None:
            next_clip = ClipForTest.model_validate(clip)
    return SessionStateResponse(
        session_id=session.id,
        status=session.status,
        current_index=session.current_index,
        clip_count=len(session.clip_queue),
        completed_count=len(session.ratings),
        next_clip=next_clip,
    )


def _float_or_none(value) -> float | None:
    return None if value is None else float(value)
