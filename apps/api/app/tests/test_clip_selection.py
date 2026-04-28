from uuid import uuid4

from app.services.clip_selection import SelectableClip, select_clip_queue


def test_select_clip_queue_returns_requested_count_without_duplicates() -> None:
    clips = [
        SelectableClip(id=uuid4(), genre_tags=[f"genre-{index}"], mood_tags=[], texture_tags=[])
        for index in range(10)
    ]

    queue = select_clip_queue(clips, count=6, seed=7)

    assert len(queue) == 6
    assert len(set(queue)) == 6


def test_select_clip_queue_spreads_genres_before_repeating() -> None:
    rock_a = SelectableClip(id=uuid4(), genre_tags=["rock"], mood_tags=[], texture_tags=[])
    rock_b = SelectableClip(id=uuid4(), genre_tags=["rock"], mood_tags=[], texture_tags=[])
    jazz = SelectableClip(id=uuid4(), genre_tags=["jazz"], mood_tags=[], texture_tags=[])
    ambient = SelectableClip(id=uuid4(), genre_tags=["ambient"], mood_tags=[], texture_tags=[])

    queue = select_clip_queue([rock_a, rock_b, jazz, ambient], count=3, seed=1)

    selected_genres = {
        next(clip for clip in [rock_a, rock_b, jazz, ambient] if clip.id == clip_id).genre_tags[0]
        for clip_id in queue
    }
    assert selected_genres == {"rock", "jazz", "ambient"}


def test_select_clip_queue_returns_all_when_catalog_smaller_than_requested() -> None:
    clips = [SelectableClip(id=uuid4(), genre_tags=[], mood_tags=[], texture_tags=[])]

    queue = select_clip_queue(clips, count=36, seed=1)

    assert queue == [clips[0].id]
