from enum import StrEnum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, computed_field


class RatingValue(StrEnum):
    LOVE = "love"
    LIKE = "like"
    DISLIKE = "dislike"
    SKIP = "skip"


class SessionStatus(StrEnum):
    STARTED = "started"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class ClipForTest(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    audio_url: str
    duration_seconds: float = 10
    title: str | None = None


class CreateSessionResponse(BaseModel):
    session_id: UUID
    clip_count: int = Field(ge=0)

    @computed_field
    @property
    def test_url(self) -> str:
        return f"/test/{self.session_id}"


class SessionStateResponse(BaseModel):
    session_id: UUID
    status: SessionStatus
    current_index: int = Field(ge=0)
    clip_count: int = Field(ge=0)
    completed_count: int = Field(default=0, ge=0)
    next_clip: ClipForTest | None = None


class RatingRequest(BaseModel):
    clip_id: UUID
    rating: RatingValue
    listen_duration_ms: int = Field(default=0, ge=0)


class RatingResponse(BaseModel):
    ok: bool = True
    current_index: int = Field(ge=0)
    clip_count: int = Field(ge=0)
    completed: bool = False
    next_clip: ClipForTest | None = None


class CompleteSessionResponse(BaseModel):
    session_id: UUID
    share_token: str

    @computed_field
    @property
    def result_url(self) -> str:
        return f"/results/{self.share_token}"


class TraitScore(BaseModel):
    name: str
    score: float


class TasteProfileResponse(BaseModel):
    session_id: UUID
    share_token: str
    summary_text: str
    top_traits: list[TraitScore] | list[dict[str, Any]]
    avoid_traits: list[TraitScore] | list[dict[str, Any]]
    search_keywords_ko: list[str]
    search_keywords_en: list[str]
    map_points_json: dict[str, Any]
    recommendation_groups_json: dict[str, Any]


class FeedbackRequest(BaseModel):
    session_id: UUID
    accuracy_score: int | None = Field(default=None, ge=1, le=5)
    learned_keywords: bool | None = None
    wants_to_search: bool | None = None
    test_length: str | None = Field(default=None, pattern="^(too_short|good|too_long)$")
    free_text: str | None = Field(default=None, max_length=2000)


class FeedbackResponse(BaseModel):
    ok: bool = True
    feedback_id: UUID
