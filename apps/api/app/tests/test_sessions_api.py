from types import SimpleNamespace
from uuid import uuid4

from app.core.db import get_session
from app.main import app
from app.models.schemas import RatingValue


class DummyDb:
    pass


def override_db():
    yield DummyDb()


def test_post_sessions_creates_queue(monkeypatch, client) -> None:
    from app.routers import sessions as router

    clip_ids = [uuid4(), uuid4()]
    clips = [
        SimpleNamespace(id=clip_ids[0], genre_tags=["pop"], mood_tags=[], texture_tags=[]),
        SimpleNamespace(id=clip_ids[1], genre_tags=["jazz"], mood_tags=[], texture_tags=[]),
    ]
    created = SimpleNamespace(id=uuid4(), clip_queue=clip_ids)
    app.dependency_overrides[get_session] = override_db
    monkeypatch.setattr(router.clip_repository, "list_audio_clips", lambda db: clips)
    monkeypatch.setattr(router.session_repository, "create_session", lambda db, clip_queue: created)

    response = client.post("/sessions")

    app.dependency_overrides.clear()
    assert response.status_code == 200
    body = response.json()
    assert body["session_id"] == str(created.id)
    assert body["clip_count"] == 2
    assert body["test_url"] == f"/test/{created.id}"


def test_get_session_returns_next_clip(monkeypatch, client) -> None:
    from app.routers import sessions as router

    session_id = uuid4()
    clip_id = uuid4()
    session = SimpleNamespace(
        id=session_id, status="started", current_index=0, clip_queue=[clip_id], ratings=[]
    )
    clip = SimpleNamespace(id=clip_id, audio_url="pending://clip", duration_seconds=10, title="Sample")
    app.dependency_overrides[get_session] = override_db
    monkeypatch.setattr(router.session_repository, "get_session", lambda db, session_id: session)
    monkeypatch.setattr(router.clip_repository, "get_clip", lambda db, clip_id: clip)

    response = client.get(f"/sessions/{session_id}")

    app.dependency_overrides.clear()
    assert response.status_code == 200
    body = response.json()
    assert body["next_clip"]["id"] == str(clip_id)
    assert body["completed_count"] == 0


def test_post_rating_rejects_clip_outside_queue(monkeypatch, client) -> None:
    from app.routers import sessions as router

    session_id = uuid4()
    queued_clip = uuid4()
    outside_clip = uuid4()
    session = SimpleNamespace(
        id=session_id, status="started", current_index=0, clip_queue=[queued_clip], ratings=[]
    )
    app.dependency_overrides[get_session] = override_db
    monkeypatch.setattr(router.session_repository, "get_session", lambda db, session_id: session)

    response = client.post(
        f"/sessions/{session_id}/ratings",
        json={"clip_id": str(outside_clip), "rating": RatingValue.LIKE, "listen_duration_ms": 500},
    )

    app.dependency_overrides.clear()
    assert response.status_code == 400
    assert "session queue" in response.json()["detail"]


def test_complete_session_creates_share_token_and_profile(monkeypatch, client) -> None:
    from app.routers import sessions as router

    session_id = uuid4()
    clip_id = uuid4()
    session = SimpleNamespace(
        id=session_id,
        status="started",
        current_index=1,
        clip_queue=[clip_id],
        share_token=None,
        ratings=[SimpleNamespace(clip_id=clip_id, rating="like", clip=None)],
    )
    clip = SimpleNamespace(
        id=clip_id,
        title="Clip",
        energy=0.8,
        valence=0.7,
        danceability=0.6,
        acousticness=0.1,
        electronicness=0.8,
        organicness=0.2,
        genre_tags=["electropop"],
        mood_tags=["bright"],
        texture_tags=["glossy"],
        instrument_tags=["synth"],
        map_x=0.2,
        map_y=0.3,
    )
    app.dependency_overrides[get_session] = override_db
    monkeypatch.setattr(router.settings, "min_total_ratings", 1)
    monkeypatch.setattr(router.settings, "min_non_skip_ratings", 1)
    monkeypatch.setattr(router.session_repository, "get_session", lambda db, session_id: session)
    monkeypatch.setattr(router.clip_repository, "get_clip", lambda db, clip_id: clip)
    monkeypatch.setattr(
        router.profile_repository,
        "save_profile",
        lambda db, session, profile_data, share_token: setattr(session, "share_token", share_token),
    )

    response = client.post(f"/sessions/{session_id}/complete")

    app.dependency_overrides.clear()
    assert response.status_code == 200
    body = response.json()
    assert body["session_id"] == str(session_id)
    assert body["share_token"]
    assert body["result_url"] == f"/results/{body['share_token']}"
