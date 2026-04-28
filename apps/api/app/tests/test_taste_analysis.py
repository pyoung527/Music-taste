from uuid import uuid4

from app.models.schemas import RatingValue
from app.services.taste_analysis import ClipSignal, RatedClip, analyze_taste


def test_analyze_taste_weights_positive_and_negative_numeric_traits() -> None:
    liked = RatedClip(
        clip=ClipSignal(
            id=uuid4(),
            title="bright electronic pulse",
            energy=0.9,
            valence=0.8,
            danceability=0.7,
            acousticness=0.1,
            electronicness=0.9,
            organicness=0.2,
            genre_tags=["electropop"],
            mood_tags=["bright"],
            texture_tags=["glossy"],
            instrument_tags=["synth"],
            map_x=0.8,
            map_y=0.6,
        ),
        rating=RatingValue.LOVE,
    )
    disliked = RatedClip(
        clip=ClipSignal(
            id=uuid4(),
            title="sad acoustic ballad",
            energy=0.2,
            valence=0.1,
            danceability=0.2,
            acousticness=0.95,
            electronicness=0.05,
            organicness=0.9,
            genre_tags=["folk"],
            mood_tags=["melancholy"],
            texture_tags=["raw"],
            instrument_tags=["acoustic guitar"],
            map_x=-0.8,
            map_y=-0.5,
        ),
        rating=RatingValue.DISLIKE,
    )

    profile = analyze_taste([liked, disliked])

    top_names = [trait["name"] for trait in profile["top_traits"]]
    avoid_names = [trait["name"] for trait in profile["avoid_traits"]]
    assert "electronicness" in top_names
    assert "electropop" in top_names
    assert "acousticness" in avoid_names
    assert "folk" in avoid_names
    assert "전자적인 사운드" in profile["search_keywords_ko"]
    assert "electronic" in profile["search_keywords_en"]


def test_analyze_taste_orders_avoid_traits_by_strongest_negative_signal() -> None:
    weak_negative = RatedClip(
        clip=ClipSignal(
            id=uuid4(),
            title="weak dislike",
            energy=0.1,
            valence=None,
            acousticness=0.1,
            genre_tags=[],
            mood_tags=[],
            texture_tags=[],
            instrument_tags=[],
        ),
        rating=RatingValue.DISLIKE,
    )
    strong_negative = RatedClip(
        clip=ClipSignal(
            id=uuid4(),
            title="strong dislike",
            energy=0.9,
            valence=None,
            electronicness=0.9,
            genre_tags=[],
            mood_tags=[],
            texture_tags=[],
            instrument_tags=[],
        ),
        rating=RatingValue.DISLIKE,
    )

    profile = analyze_taste([weak_negative, strong_negative])

    assert profile["avoid_traits"][0]["name"] in {"energy", "electronicness"}
    assert profile["avoid_traits"][0]["score"] == -1.0


def test_analyze_taste_ignores_skip_for_preference_scoring() -> None:
    skipped = RatedClip(
        clip=ClipSignal(
            id=uuid4(),
            title="skipped clip",
            energy=1,
            valence=1,
            genre_tags=["noise"],
            mood_tags=[],
            texture_tags=[],
            instrument_tags=[],
        ),
        rating=RatingValue.SKIP,
    )

    profile = analyze_taste([skipped])

    assert profile["top_traits"] == []
    assert profile["avoid_traits"] == []
    assert profile["summary_text"] == "아직 취향을 판단할 충분한 선호 신호가 없어요."


def test_analyze_taste_outputs_map_points_for_all_rated_clips() -> None:
    clip_id = uuid4()
    rated = RatedClip(
        clip=ClipSignal(
            id=clip_id,
            title="map clip",
            energy=0.5,
            valence=0.5,
            genre_tags=[],
            mood_tags=[],
            texture_tags=[],
            instrument_tags=[],
            map_x=0.2,
            map_y=-0.3,
        ),
        rating=RatingValue.LIKE,
    )

    profile = analyze_taste([rated])

    assert profile["map_points_json"]["points"] == [
        {"clip_id": str(clip_id), "title": "map clip", "x": 0.2, "y": -0.3, "rating": "like"}
    ]
