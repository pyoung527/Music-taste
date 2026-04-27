import uuid
from datetime import datetime
from decimal import Decimal
from typing import Optional

from typing import Any

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Integer, Numeric, Text, UniqueConstraint, func
from sqlalchemy.dialects.postgresql import ARRAY, JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class AudioClip(Base):
    __tablename__ = "audio_clips"
    __table_args__ = (
        CheckConstraint(
            "source_type in ('ai_generated', 'royalty_free', 'creative_commons', 'internal')",
            name="audio_clips_source_type_check",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(Text, nullable=False)
    audio_url: Mapped[str] = mapped_column(Text, nullable=False)
    source_type: Mapped[str] = mapped_column(Text, nullable=False)
    duration_seconds: Mapped[Decimal] = mapped_column(Numeric, nullable=False, default=10)
    bpm: Mapped[Optional[Decimal]] = mapped_column(Numeric)
    energy: Mapped[Optional[Decimal]] = mapped_column(Numeric)
    valence: Mapped[Optional[Decimal]] = mapped_column(Numeric)
    danceability: Mapped[Optional[Decimal]] = mapped_column(Numeric)
    acousticness: Mapped[Optional[Decimal]] = mapped_column(Numeric)
    electronicness: Mapped[Optional[Decimal]] = mapped_column(Numeric)
    organicness: Mapped[Optional[Decimal]] = mapped_column(Numeric)
    vocal_type: Mapped[Optional[str]] = mapped_column(Text)
    instrument_tags: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, default=list)
    genre_tags: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, default=list)
    mood_tags: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, default=list)
    texture_tags: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, default=list)
    map_x: Mapped[Optional[Decimal]] = mapped_column(Numeric)
    map_y: Mapped[Optional[Decimal]] = mapped_column(Numeric)
    license: Mapped[Optional[str]] = mapped_column(Text)
    source_url: Mapped[Optional[str]] = mapped_column(Text)
    generation_prompt: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    ratings: Mapped[list["ClipRating"]] = relationship(back_populates="clip")


class TasteSession(Base):
    __tablename__ = "taste_sessions"
    __table_args__ = (
        CheckConstraint("status in ('started', 'completed', 'abandoned')", name="taste_sessions_status_check"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    anonymous_user_id: Mapped[Optional[str]] = mapped_column(Text)
    status: Mapped[str] = mapped_column(Text, nullable=False, default="started")
    clip_queue: Mapped[list[uuid.UUID]] = mapped_column(ARRAY(UUID(as_uuid=True)), nullable=False, default=list)
    current_index: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    result_json: Mapped[Optional[dict]] = mapped_column(JSONB)
    share_token: Mapped[Optional[str]] = mapped_column(Text, unique=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    ratings: Mapped[list["ClipRating"]] = relationship(back_populates="session", cascade="all, delete-orphan")
    profile: Mapped[Optional["TasteProfile"]] = relationship(back_populates="session", cascade="all, delete-orphan")
    feedback: Mapped[list["SessionFeedback"]] = relationship(back_populates="session", cascade="all, delete-orphan")


class ClipRating(Base):
    __tablename__ = "clip_ratings"
    __table_args__ = (
        CheckConstraint("rating in ('love', 'like', 'dislike', 'skip')", name="clip_ratings_rating_check"),
        UniqueConstraint("session_id", "clip_id", name="clip_ratings_session_clip_key"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("taste_sessions.id", ondelete="CASCADE"), nullable=False)
    clip_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("audio_clips.id"), nullable=False)
    rating: Mapped[str] = mapped_column(Text, nullable=False)
    listen_duration_ms: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    session: Mapped[TasteSession] = relationship(back_populates="ratings")
    clip: Mapped[AudioClip] = relationship(back_populates="ratings")


class TasteProfile(Base):
    __tablename__ = "taste_profiles"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("taste_sessions.id", ondelete="CASCADE"), nullable=False, unique=True)
    summary_text: Mapped[str] = mapped_column(Text, nullable=False)
    top_traits: Mapped[Any] = mapped_column(JSONB, nullable=False)
    avoid_traits: Mapped[Any] = mapped_column(JSONB, nullable=False)
    search_keywords_ko: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, default=list)
    search_keywords_en: Mapped[list[str]] = mapped_column(ARRAY(Text), nullable=False, default=list)
    map_points_json: Mapped[dict] = mapped_column(JSONB, nullable=False)
    recommendation_groups_json: Mapped[dict] = mapped_column(JSONB, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    session: Mapped[TasteSession] = relationship(back_populates="profile")


class SessionFeedback(Base):
    __tablename__ = "session_feedback"
    __table_args__ = (
        CheckConstraint("accuracy_score between 1 and 5", name="session_feedback_accuracy_score_check"),
        CheckConstraint("test_length in ('too_short', 'good', 'too_long')", name="session_feedback_test_length_check"),
    )

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("taste_sessions.id", ondelete="CASCADE"), nullable=False)
    accuracy_score: Mapped[Optional[int]] = mapped_column(Integer)
    learned_keywords: Mapped[Optional[bool]]
    wants_to_search: Mapped[Optional[bool]]
    test_length: Mapped[Optional[str]] = mapped_column(Text)
    free_text: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    session: Mapped[TasteSession] = relationship(back_populates="feedback")
