from types import SimpleNamespace
from uuid import uuid4

from app.core.db import get_session
from app.main import app


class DummyDb:
    pass


def override_db():
    yield DummyDb()


def test_get_result_by_share_token(monkeypatch, client) -> None:
    from app.routers import results as router

    session_id = uuid4()
    session = SimpleNamespace(id=session_id, share_token="share123")
    profile = SimpleNamespace(
        summary_text="전자적인 사운드 쪽에 반응이 좋아요.",
        top_traits=[{"name": "electronicness", "score": 1.8}],
        avoid_traits=[],
        search_keywords_ko=["전자적인 사운드"],
        search_keywords_en=["electronic"],
        map_points_json={"points": []},
        recommendation_groups_json={"search_prompts": ["electronic playlist"]},
    )
    app.dependency_overrides[get_session] = override_db
    monkeypatch.setattr(
        router.profile_repository,
        "get_profile_by_share_token",
        lambda db, share_token: (session, profile),
    )

    response = client.get("/results/share123")

    app.dependency_overrides.clear()
    assert response.status_code == 200
    body = response.json()
    assert body["session_id"] == str(session_id)
    assert body["share_token"] == "share123"
    assert body["search_keywords_en"] == ["electronic"]


def test_post_feedback_returns_feedback_id(monkeypatch, client) -> None:
    from app.routers import feedback as router

    session_id = uuid4()
    feedback_id = uuid4()
    app.dependency_overrides[get_session] = override_db
    monkeypatch.setattr(
        router.feedback_repository,
        "save_feedback",
        lambda db, **kwargs: SimpleNamespace(id=feedback_id),
    )

    response = client.post(
        "/feedback",
        json={
            "session_id": str(session_id),
            "accuracy_score": 4,
            "learned_keywords": True,
            "wants_to_search": True,
            "test_length": "good",
            "free_text": "useful",
        },
    )

    app.dependency_overrides.clear()
    assert response.status_code == 200
    assert response.json() == {"ok": True, "feedback_id": str(feedback_id)}
