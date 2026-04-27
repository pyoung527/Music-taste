# Music Taste Map MVP PRD v0.1

> **Status:** Draft  
> **Owner:** Young  
> **Product type:** Web MVP for real user testing  
> **Tech stack:** Next.js, FastAPI, PostgreSQL, Supabase  
> **Primary value:** Help ordinary listeners understand and describe their music taste.

---

## 1. Product Summary

Music Taste Map is a web service where users listen to short 10-second music clips and swipe like/dislike, similar to Tinder. After 30–40 ratings, the service generates a visual music taste map, explains the user's preferred sound/style in plain language, and gives practical search keywords and recommendation directions.

This is not primarily a music streaming service. The MVP should focus on **taste analysis**: helping users discover what their preferred sounds, tempo, texture, mood, and style are called.

### One-liner

> Swipe through 10-second music clips and discover the words, styles, and sound traits that describe your music taste.

---

## 2. Problem Statement

Many ordinary music listeners know what they like when they hear it, but they do not know the right vocabulary to search for similar music.

Common user problems:

- “I like this kind of sound, but I don’t know what genre or keyword to search.”
- “Spotify recommends things, but I don’t understand why.”
- “Genres are too broad; I need words for mood, texture, tempo, vocal style, and production style.”
- “I want to explore new music near my taste, but not randomly.”

Existing music platforms are optimized for playback and recommendation, not for explaining taste.

---

## 3. Target Users

### Primary user

General music listeners who:

- Listen to music casually or semi-actively.
- Use Spotify, YouTube, Apple Music, or similar platforms.
- Have difficulty describing their taste in searchable terms.
- Want to find more music similar to what they already like.
- Are interested in a fun, quiz-like discovery experience.

### Not primary for MVP

- Professional DJs
- Music producers
- Musicologists
- Hardcore genre experts
- Streaming-power users who already maintain detailed playlists by microgenre

---

## 4. Product Goals

### MVP goals

1. Let a user complete a music taste test in under 5–7 minutes.
2. Collect enough preference signals from 30–40 short clips.
3. Generate a useful taste profile from simple, explainable feature scoring.
4. Show the user a visual taste map.
5. Provide search keywords in Korean and English.
6. Provide recommendation groups that help the user continue exploration on Spotify/YouTube/Apple Music.
7. Support a 50-person closed beta test.

### Non-goals for MVP

- Full streaming platform
- Automatic Spotify playlist creation
- Complex ML model training
- Social feed
- Paid subscription
- Mobile native app
- Real-time collaborative features
- User-uploaded music

---

## 5. Success Metrics

For the first closed beta of ~50 users:

### Primary success metric

At least 60% of users answer positively to:

> “This result helped me describe my music taste better.”

### Secondary metrics

- ≥60% say the suggested search keywords are useful.
- ≥50% say they would search or listen using the recommended keywords.
- ≥70% complete the test once started.
- Median completion time under 7 minutes.
- ≥50% say the taste map is understandable.
- Average result satisfaction score ≥3.5/5.

### Qualitative learning goals

- Which result explanations feel accurate?
- Which music vocabulary is confusing?
- Is 10 seconds enough to judge a clip?
- Is 30–40 clips too long?
- Do users prefer “fun personality result” or “accurate analysis” tone?

---

## 6. User Journey

### 6.1 Landing

User sees:

- What the product does
- Estimated time: “약 5분”
- CTA: “음악 취향 테스트 시작하기”
- Optional: privacy note that clips are used for taste analysis, not social posting

### 6.2 Taste Test

User listens to short clips one by one.

Each card contains:

- Audio player with auto-play if browser permits
- Clip title or neutral label, e.g. “Sample 12”
- Progress indicator, e.g. `12 / 36`
- Action buttons and swipe gestures:
  - Dislike
  - Skip / Not sure
  - Like
  - Love

User should be able to:

- Replay the 10-second clip
- Pause/resume
- Use keyboard shortcuts on desktop
- Swipe on mobile

### 6.3 Analysis Loading

After enough ratings, user sees:

- “취향을 분석하고 있어요”
- Short loading state, ideally under 3 seconds

### 6.4 Result Page

Result page contains:

1. Taste summary
2. Taste map
3. Top preferred traits
4. Avoided traits
5. Search keywords in Korean/English
6. Recommendation groups
7. Shareable result URL
8. Feedback questions

---

## 7. Core Requirements

## 7.1 Landing Page

### Functional requirements

- Show clear value proposition.
- Explain that user will listen to short clips and swipe.
- Start a new anonymous taste session.
- Do not require login for MVP.

### Acceptance criteria

- User can start test within one click from landing page.
- Starting test creates a `taste_sessions` row.
- User is routed to `/test/:sessionId` or equivalent.

---

## 7.2 Taste Session

### Functional requirements

- Backend creates an anonymous session.
- Session stores status: `started`, `completed`, `abandoned`.
- Session receives an ordered list of clips.
- Clip selection should cover diverse music traits.

### Clip count

- Default: 36 clips.
- Minimum valid result: 24 non-skip ratings or 30 total interactions.

### Acceptance criteria

- A new user receives a diverse clip queue.
- Refreshing the page does not lose session progress.
- Completed sessions cannot accidentally duplicate ratings for the same clip.

---

## 7.3 Audio Clip Player

### Functional requirements

- Play 10-second audio clips.
- Show play/pause state.
- Allow replay.
- Stop current clip when moving to next.
- Handle browser auto-play restrictions gracefully.

### Acceptance criteria

- User can listen before rating.
- User can rate even if clip fails, but failure is logged.
- Clip playback should start within acceptable latency after user interaction.

---

## 7.4 Rating Interaction

### Rating options

- `love`: strong positive signal
- `like`: positive signal
- `dislike`: negative signal
- `skip`: neutral / insufficient judgment

### Functional requirements

- Support button interaction.
- Support swipe gestures on mobile and desktop pointer devices.
- Store rating immediately after action.
- Track listen duration before rating.

### Acceptance criteria

- Each rating creates one `clip_ratings` row.
- Duplicate rating for the same session/clip is prevented or overwritten deterministically.
- UI moves to next clip after successful rating.

---

## 7.5 Taste Analysis

### Functional requirements

Backend computes a taste profile from clip features and ratings.

Rating weights:

```text
love: +2.0
like: +1.0
skip: 0.0
dislike: -1.0
```

The analysis should calculate:

- Preferred BPM range
- Preferred energy range
- Preferred valence range
- Preferred genre tags
- Preferred mood tags
- Preferred texture tags
- Preferred vocal traits
- Preferred instrumentation
- Avoided traits
- Taste center coordinates for map
- Recommendation groups
- Korean and English search keywords

### Acceptance criteria

- Given deterministic ratings and clip data, analysis output is deterministic.
- The profile can be regenerated from stored ratings.
- The result is explainable without black-box ML.

---

## 7.6 Taste Map

### Initial map axes

Use a simple 2D map for MVP:

```text
X-axis: Organic ←→ Electronic
Y-axis: Calm ←→ Energetic
```

Each clip has precomputed or feature-derived coordinates:

- `x = electronicness - organicness`
- `y = energy`

The map shows:

- Liked clips
- Loved clips
- Disliked clips
- User taste center
- Optional cluster labels

### Acceptance criteria

- User can visually understand where their liked/disliked clips are.
- Taste center is visible.
- Labels explain the axes in plain language.

---

## 7.7 Taste Explanation

### Functional requirements

Generate a result summary in approachable Korean.

Example:

> 당신은 80–110 BPM의 차분한 음악에 강하게 반응했습니다. 특히 몽환적인 잔향, 부드러운 보컬, 신스 패드, 밤에 듣기 좋은 분위기를 선호합니다. 장르적으로는 dream pop, bedroom pop, alt R&B, downtempo와 가깝습니다.

The summary should include:

- 2–4 sentence overview
- 3–6 top traits
- 2–4 avoided traits
- 5–10 Korean search keywords
- 5–10 English search keywords

### Acceptance criteria

- Explanation avoids overly technical wording unless paired with plain-language explanation.
- Terms like “dream pop” or “downtempo” should be accompanied by Korean descriptions.
- Result should feel useful for music search.

---

## 7.8 Recommendation Groups

### MVP recommendation type

MVP does not need fully personalized track playback. It should provide recommendation directions and searchable groups.

Groups:

1. **Safe Zone** — very likely to match user taste
2. **Adjacent Zone** — nearby styles for exploration
3. **Discovery Zone** — slightly more adventurous but related

Each group contains:

- Group title
- Explanation
- Search keywords
- Optional artist/track examples if legally and practically available via metadata
- Spotify/YouTube search links generated from query text

### Acceptance criteria

- User can click a search link and continue exploration externally.
- Recommendation does not rely on restricted Spotify audio features.
- Search queries are generated from our own tags and analysis.

---

## 7.9 Feedback Collection

### Functional requirements

After result page, ask short feedback:

1. “결과가 내 취향을 잘 설명했나요?” 1–5
2. “새롭게 알게 된 검색어가 있었나요?” yes/no
3. “추천 키워드로 음악을 찾아보고 싶나요?” yes/no
4. “테스트 길이는 어땠나요?” too short / good / too long
5. Free-text feedback

### Acceptance criteria

- Feedback is linked to session ID.
- Feedback can be exported for beta analysis.

---

## 8. Data Strategy

## 8.1 Audio Source Strategy

Recommended MVP approach:

> Use a mixed library of AI-generated and license-safe clips for taste diagnosis. Do not depend on Spotify/YouTube as the core audio source.

### Why

- Spotify preview URLs and audio features are restricted for many new apps.
- Spotify content cannot be used to train or ingest into AI/ML models under platform policy.
- YouTube metadata is available, but not structured enough for audio taste analysis.
- AI/royalty-free clips let us control feature labels and avoid rights issues.

### Initial library size

- MVP internal test: 80–120 clips
- Closed beta: 150–300 clips

Each clip should be 10 seconds or have a 10-second highlight segment.

---

## 8.2 Clip Metadata Schema

Each clip needs manually curated or generated labels.

Required fields:

- `id`
- `title`
- `audio_url`
- `source_type`
- `duration_seconds`
- `bpm`
- `energy`
- `valence`
- `danceability`
- `acousticness`
- `electronicness`
- `organicness`
- `vocal_type`
- `instrument_tags`
- `genre_tags`
- `mood_tags`
- `texture_tags`
- `map_x`
- `map_y`

Optional fields:

- `license`
- `source_url`
- `generation_prompt`
- `artist_name`
- `display_name`

---

## 9. Database Model

## 9.1 `audio_clips`

```sql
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
```

## 9.2 `taste_sessions`

```sql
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
```

## 9.3 `clip_ratings`

```sql
create table clip_ratings (
  id uuid primary key default gen_random_uuid(),
  session_id uuid not null references taste_sessions(id) on delete cascade,
  clip_id uuid not null references audio_clips(id),
  rating text not null check (rating in ('love', 'like', 'dislike', 'skip')),
  listen_duration_ms integer not null default 0,
  created_at timestamptz not null default now(),
  unique(session_id, clip_id)
);
```

## 9.4 `taste_profiles`

```sql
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
```

## 9.5 `session_feedback`

```sql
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
```

---

## 10. API Requirements

Base API: FastAPI

### `POST /sessions`

Create a new taste session.

Response:

```json
{
  "session_id": "uuid",
  "clip_count": 36
}
```

### `GET /sessions/{session_id}`

Get session state and next clip info.

Response includes:

```json
{
  "session_id": "uuid",
  "status": "started",
  "current_index": 4,
  "clip_count": 36,
  "next_clip": {
    "id": "uuid",
    "audio_url": "https://...",
    "duration_seconds": 10
  }
}
```

### `POST /sessions/{session_id}/ratings`

Submit a clip rating.

Request:

```json
{
  "clip_id": "uuid",
  "rating": "like",
  "listen_duration_ms": 8421
}
```

Response:

```json
{
  "ok": true,
  "next_index": 5,
  "completed": false
}
```

### `POST /sessions/{session_id}/complete`

Complete session and generate result.

Response:

```json
{
  "session_id": "uuid",
  "result_url": "/results/share-token"
}
```

### `GET /results/{share_token}`

Return result profile.

### `POST /sessions/{session_id}/feedback`

Submit feedback.

---

## 11. System Architecture

```text
Browser / Next.js
  ├─ Landing page
  ├─ Test page
  ├─ Result page
  └─ Feedback form
        │
        ▼
FastAPI Backend
  ├─ Session API
  ├─ Rating API
  ├─ Taste analysis service
  ├─ Result API
  └─ Feedback API
        │
        ▼
Supabase / PostgreSQL
  ├─ audio_clips
  ├─ taste_sessions
  ├─ clip_ratings
  ├─ taste_profiles
  └─ session_feedback
        │
        ▼
Supabase Storage / CDN
  └─ 10-second audio clips
```

---

## 12. Privacy and Policy Notes

- MVP should allow anonymous sessions.
- Do not require OAuth login.
- Do not store personally identifiable data unless needed.
- Do not use Spotify audio content as ML training material.
- Do not depend on restricted Spotify Web API audio features for core MVP.
- Store only behavioral ratings and optional feedback.
- Result sharing should use an unguessable `share_token`.

---

## 13. Open Questions

1. Should the result tone be more “Spotify Wrapped style” or more “accurate music analysis style”?
2. What is the initial clip generation/collection process?
3. Should clips have visible labels during the test, or should labels be hidden to avoid bias?
4. Should the user be allowed to choose preferred language at start?
5. Should first beta require email collection, or stay fully anonymous?
6. How many samples are enough for a reliable first result: 24, 30, or 36?
7. How much AI-generated music is acceptable before users feel the test is artificial?

---

## 14. MVP Milestones

### Milestone 1: Planning and Setup

- Finalize PRD
- Write architecture document
- Create repo structure
- Configure Next.js, FastAPI, PostgreSQL/Supabase

### Milestone 2: Data Foundation

- Create DB migrations
- Prepare 80–120 seed clips
- Define clip tagging taxonomy
- Upload clips to storage
- Seed metadata

### Milestone 3: Taste Test UX

- Landing page
- Test session creation
- Audio player
- Swipe/buttons
- Progress tracking
- Rating persistence

### Milestone 4: Analysis and Result

- Preference scoring logic
- Taste map data generation
- Result page
- Search keyword generation
- Recommendation group generation

### Milestone 5: Beta Feedback

- Feedback form
- Analytics export
- Closed beta deployment
- Post-test analysis report

---

## 15. Definition of Done for MVP

The MVP is done when:

- A user can complete the full test without login.
- At least 80 seeded clips are available.
- Ratings are stored in PostgreSQL.
- Backend generates deterministic taste profiles.
- Result page shows summary, traits, map, keywords, and recommendation groups.
- Result can be shared with a link.
- Feedback is collected.
- The app is deployed and usable by 50 closed beta users.
