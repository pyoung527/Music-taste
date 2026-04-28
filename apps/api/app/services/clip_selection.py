import random
from dataclasses import dataclass, field
from uuid import UUID


@dataclass(frozen=True)
class SelectableClip:
    id: UUID
    genre_tags: list[str] = field(default_factory=list)
    mood_tags: list[str] = field(default_factory=list)
    texture_tags: list[str] = field(default_factory=list)


def select_clip_queue(clips: list[SelectableClip], count: int, seed: int | None = None) -> list[UUID]:
    if count <= 0 or not clips:
        return []

    rng = random.Random(seed)
    remaining = clips[:]
    rng.shuffle(remaining)

    selected: list[SelectableClip] = []
    covered_genres: set[str] = set()
    covered_moods: set[str] = set()
    covered_textures: set[str] = set()

    while remaining and len(selected) < count:
        best = max(
            remaining,
            key=lambda clip: _diversity_score(clip, covered_genres, covered_moods, covered_textures),
        )
        selected.append(best)
        remaining.remove(best)
        covered_genres.update(_normalized(best.genre_tags))
        covered_moods.update(_normalized(best.mood_tags))
        covered_textures.update(_normalized(best.texture_tags))

    return [clip.id for clip in selected]


def _diversity_score(
    clip: SelectableClip,
    covered_genres: set[str],
    covered_moods: set[str],
    covered_textures: set[str],
) -> tuple[int, int, int]:
    genres = set(_normalized(clip.genre_tags))
    moods = set(_normalized(clip.mood_tags))
    textures = set(_normalized(clip.texture_tags))
    return (
        len(genres - covered_genres),
        len(moods - covered_moods),
        len(textures - covered_textures),
    )


def _normalized(tags: list[str]) -> list[str]:
    return [tag.strip().lower() for tag in tags if tag.strip()]
