from uuid import uuid4

from pydantic import ValidationError

from app.models.schemas import (
    ClipForTest,
    CreateSessionResponse,
    FeedbackRequest,
    RatingRequest,
    RatingValue,
    SessionStateResponse,
    SessionStatus,
)


def test_rating_request_accepts_expected_rating_values() -> None:
    request = RatingRequest(clip_id=uuid4(), rating=RatingValue.LOVE, listen_duration_ms=1200)

    assert request.rating == RatingValue.LOVE
    assert request.listen_duration_ms == 1200


def test_rating_request_rejects_negative_listen_duration() -> None:
    try:
        RatingRequest(clip_id=uuid4(), rating=RatingValue.LIKE, listen_duration_ms=-1)
    except ValidationError as exc:
        assert "greater than or equal to 0" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("negative listen duration should be invalid")


def test_session_state_response_contains_next_clip_contract() -> None:
    clip_id = uuid4()
    session_id = uuid4()

    state = SessionStateResponse(
        session_id=session_id,
        status=SessionStatus.STARTED,
        current_index=0,
        clip_count=1,
        completed_count=0,
        next_clip=ClipForTest(id=clip_id, audio_url="pending://clip", duration_seconds=10),
    )

    assert state.session_id == session_id
    assert state.next_clip is not None
    assert state.next_clip.id == clip_id


def test_create_session_response_includes_test_url() -> None:
    session_id = uuid4()

    response = CreateSessionResponse(session_id=session_id, clip_count=36)

    assert response.test_url == f"/test/{session_id}"


def test_feedback_request_requires_valid_score_range() -> None:
    try:
        FeedbackRequest(session_id=uuid4(), accuracy_score=6)
    except ValidationError as exc:
        assert "less than or equal to 5" in str(exc)
    else:  # pragma: no cover
        raise AssertionError("accuracy score above 5 should be invalid")
