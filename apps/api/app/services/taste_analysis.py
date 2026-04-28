from dataclasses import dataclass, field
from uuid import UUID

from app.models.schemas import RatingValue

RATING_WEIGHTS: dict[RatingValue, float] = {
    RatingValue.LOVE: 2.0,
    RatingValue.LIKE: 1.0,
    RatingValue.SKIP: 0.0,
    RatingValue.DISLIKE: -1.0,
}

NUMERIC_TRAIT_LABELS_KO = {
    "energy": "에너지 있는 사운드",
    "valence": "밝은 무드",
    "danceability": "리듬감 있는 사운드",
    "acousticness": "어쿠스틱한 질감",
    "electronicness": "전자적인 사운드",
    "organicness": "유기적인 연주감",
}

NUMERIC_TRAIT_LABELS_EN = {
    "energy": "high energy",
    "valence": "bright mood",
    "danceability": "danceable",
    "acousticness": "acoustic",
    "electronicness": "electronic",
    "organicness": "organic instrumentation",
}

NUMERIC_TRAITS = tuple(NUMERIC_TRAIT_LABELS_EN.keys())


@dataclass(frozen=True)
class ClipSignal:
    id: UUID
    title: str
    energy: float | None = None
    valence: float | None = None
    danceability: float | None = None
    acousticness: float | None = None
    electronicness: float | None = None
    organicness: float | None = None
    genre_tags: list[str] = field(default_factory=list)
    mood_tags: list[str] = field(default_factory=list)
    texture_tags: list[str] = field(default_factory=list)
    instrument_tags: list[str] = field(default_factory=list)
    map_x: float | None = None
    map_y: float | None = None


@dataclass(frozen=True)
class RatedClip:
    clip: ClipSignal
    rating: RatingValue


def analyze_taste(rated_clips: list[RatedClip]) -> dict:
    trait_scores: dict[str, float] = {}
    map_points = []

    for rated in rated_clips:
        clip = rated.clip
        weight = RATING_WEIGHTS[rated.rating]
        map_points.append(
            {
                "clip_id": str(clip.id),
                "title": clip.title,
                "x": float(clip.map_x or 0),
                "y": float(clip.map_y or 0),
                "rating": rated.rating.value,
            }
        )
        if weight == 0:
            continue

        for trait in NUMERIC_TRAITS:
            value = getattr(clip, trait)
            if value is not None:
                trait_scores[trait] = trait_scores.get(trait, 0.0) + float(value) * weight

        for tag in clip.genre_tags + clip.mood_tags + clip.texture_tags + clip.instrument_tags:
            normalized = tag.strip().lower()
            if normalized:
                trait_scores[normalized] = trait_scores.get(normalized, 0.0) + weight

    top_traits = _rank_traits(trait_scores, positive=True)
    avoid_traits = _rank_traits(trait_scores, positive=False)
    keywords_ko, keywords_en = _keywords(top_traits)

    return {
        "summary_text": _summary_text(top_traits),
        "top_traits": top_traits,
        "avoid_traits": avoid_traits,
        "search_keywords_ko": keywords_ko,
        "search_keywords_en": keywords_en,
        "map_points_json": {"points": map_points},
        "recommendation_groups_json": _recommendation_groups(keywords_ko, keywords_en),
    }


def _rank_traits(scores: dict[str, float], *, positive: bool) -> list[dict[str, float | str]]:
    items = [(name, score) for name, score in scores.items() if score > 0 if positive]
    if not positive:
        items = [(name, score) for name, score in scores.items() if score < 0]
    return [
        {"name": name, "score": round(score, 3)}
        for name, score in sorted(items, key=lambda item: abs(item[1]), reverse=True)[:8]
    ]


def _keywords(top_traits: list[dict[str, float | str]]) -> tuple[list[str], list[str]]:
    ko: list[str] = []
    en: list[str] = []
    for trait in top_traits:
        name = str(trait["name"])
        ko.append(NUMERIC_TRAIT_LABELS_KO.get(name, name))
        en.append(NUMERIC_TRAIT_LABELS_EN.get(name, name))
    return _unique(ko)[:8], _unique(en)[:8]


def _summary_text(top_traits: list[dict[str, float | str]]) -> str:
    if not top_traits:
        return "아직 취향을 판단할 충분한 선호 신호가 없어요."
    names = [str(trait["name"]) for trait in top_traits[:3]]
    labels = [NUMERIC_TRAIT_LABELS_KO.get(name, name) for name in names]
    return " · ".join(labels) + " 쪽에 반응이 좋아요."


def _recommendation_groups(keywords_ko: list[str], keywords_en: list[str]) -> dict:
    return {
        "search_prompts": [f"{keyword} playlist" for keyword in keywords_en[:5]],
        "ko_keywords": keywords_ko,
        "en_keywords": keywords_en,
    }


def _unique(values: list[str]) -> list[str]:
    seen = set()
    result = []
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return result
