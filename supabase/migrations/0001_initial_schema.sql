create extension if not exists "pgcrypto";

create table audio_clips (
  id uuid primary key default gen_random_uuid(),
  title text not null,
  audio_url text not null,
  source_type text not null check (source_type in ('ai_generated', 'royalty_free', 'creative_commons', 'internal')),
  duration_seconds numeric not null default 10,
  bpm numeric,
  energy numeric,
  valence numeric,
  danceability numeric,
  acousticness numeric,
  electronicness numeric,
  organicness numeric,
  vocal_type text,
  instrument_tags text[] not null default '{}',
  genre_tags text[] not null default '{}',
  mood_tags text[] not null default '{}',
  texture_tags text[] not null default '{}',
  map_x numeric,
  map_y numeric,
  license text,
  source_url text,
  generation_prompt text,
  created_at timestamptz not null default now()
);

create table taste_sessions (
  id uuid primary key default gen_random_uuid(),
  anonymous_user_id text,
  status text not null default 'started' check (status in ('started', 'completed', 'abandoned')),
  clip_queue uuid[] not null default '{}',
  current_index integer not null default 0,
  result_json jsonb,
  share_token text unique,
  started_at timestamptz not null default now(),
  completed_at timestamptz
);

create table clip_ratings (
  id uuid primary key default gen_random_uuid(),
  session_id uuid not null references taste_sessions(id) on delete cascade,
  clip_id uuid not null references audio_clips(id),
  rating text not null check (rating in ('love', 'like', 'dislike', 'skip')),
  listen_duration_ms integer not null default 0,
  created_at timestamptz not null default now(),
  unique(session_id, clip_id)
);

create table taste_profiles (
  id uuid primary key default gen_random_uuid(),
  session_id uuid not null unique references taste_sessions(id) on delete cascade,
  summary_text text not null,
  top_traits jsonb not null,
  avoid_traits jsonb not null,
  search_keywords_ko text[] not null default '{}',
  search_keywords_en text[] not null default '{}',
  map_points_json jsonb not null,
  recommendation_groups_json jsonb not null,
  created_at timestamptz not null default now()
);

create table session_feedback (
  id uuid primary key default gen_random_uuid(),
  session_id uuid not null references taste_sessions(id) on delete cascade,
  accuracy_score integer check (accuracy_score between 1 and 5),
  learned_keywords boolean,
  wants_to_search boolean,
  test_length text check (test_length in ('too_short', 'good', 'too_long')),
  free_text text,
  created_at timestamptz not null default now()
);

create index idx_clip_ratings_session_id on clip_ratings(session_id);
create index idx_taste_sessions_share_token on taste_sessions(share_token);
create index idx_taste_profiles_session_id on taste_profiles(session_id);
create index idx_audio_clips_source_type on audio_clips(source_type);
create index idx_audio_clips_genre_tags on audio_clips using gin(genre_tags);
create index idx_audio_clips_mood_tags on audio_clips using gin(mood_tags);
create index idx_audio_clips_texture_tags on audio_clips using gin(texture_tags);
