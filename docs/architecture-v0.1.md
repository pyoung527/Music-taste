# Music Taste Map MVP Architecture v0.1

> **Status:** Draft  
> **Related PRD:** `docs/prd-v0.1.md`  
> **Tech stack:** Next.js, FastAPI, PostgreSQL, Supabase  
> **Primary architecture goal:** Build a simple, explainable, testable web MVP for 50-person closed beta.

---

## 1. Architecture Summary

Music Taste Map MVP is a two-app web system:

1. **Next.js frontend** for landing, swipe-based music test, result visualization, and feedback.
2. **FastAPI backend** for session orchestration, rating persistence, deterministic taste analysis, result generation, and feedback collection.

Data is stored in **Supabase PostgreSQL**. Audio clips are served from **Supabase Storage** or another CDN-backed object storage. The MVP avoids relying on restricted Spotify/YouTube audio APIs for core analysis.

```text
User Browser
  │
  ▼
Next.js Web App
  │  REST/JSON
  ▼
FastAPI Backend
  │
  ├── Supabase PostgreSQL
  └── Supabase Storage / CDN
```

---

## 2. Architectural Principles

### 2.1 MVP-first

Prefer simple, deterministic systems over complex ML or streaming integrations.

### 2.2 Explainability-first

The taste profile must be explainable from feature labels and rating weights. No black-box recommendation model in MVP.

### 2.3 Rights-safe by default

The core product should use AI-generated, internal, royalty-free, or Creative Commons clips with known licensing. Spotify/YouTube should be used only for search links or optional metadata enrichment later.

### 2.4 Anonymous-first

No login required for MVP. Sessions are anonymous and shareable via unguessable share tokens.

### 2.5 Fast beta iteration

The system should make it easy to update clips, tags, scoring rules, and result copy without large migrations.

---

## 3. Repository Structure

Recommended monorepo layout:

```text
music-taste-mvp/
  apps/
    web/                         # Next.js frontend
      app/
        page.tsx                 # Landing
        test/[sessionId]/page.tsx
        results/[shareToken]/page.tsx
      components/
        audio/
        taste-test/
        taste-map/
        results/
        feedback/
      lib/
        api.ts
        types.ts
        audio.ts
      package.json

    api/                         # FastAPI backend
      app/
        main.py
        core/
          config.py
          db.py
          errors.py
        models/
          schemas.py             # Pydantic request/response schemas
        routers/
          sessions.py
          results.py
          feedback.py
          health.py
        services/
          clip_selection.py
          rating_service.py
          taste_analysis.py
          result_copy.py
          share_tokens.py
        repositories/
          clips.py
          sessions.py
          ratings.py
          profiles.py
          feedback.py
        tests/
          test_taste_analysis.py
          test_clip_selection.py
          test_sessions_api.py
      pyproject.toml

  packages/
    shared/                      # Optional shared TS schema/types later

  supabase/
    migrations/
    seed/
      audio_clips_seed.csv

  docs/
    prd-v0.1.md
    architecture-v0.1.md
    implementation-plan-v0.1.md

  scripts/
    seed_clips.py
    validate_clip_metadata.py

  .env.example
  README.md
```

For MVP speed, `packages/shared` can be skipped initially. Keep frontend and backend schemas manually aligned through OpenAPI-generated docs or copied types.

---

## 4. Runtime Components

## 4.1 Next.js Frontend

Responsibilities:

- Render landing page.
- Create taste session through backend.
- Render swipe/audio test flow.
- Submit ratings.
- Render result profile and taste map.
- Submit beta feedback.

Recommended frontend choices:

- **Next.js App Router**
- **Tailwind CSS** for styling
- **Framer Motion** for swipe/card animation
- **Howler.js** or native `HTMLAudioElement` for MVP playback
- **ECharts/Recharts** for taste map; ECharts is flexible for scatter/map-like chart
- **Zod** optional for client-side API response validation

### Frontend routes

```text
/                         Landing
/test/[sessionId]          Taste test
/results/[shareToken]      Public result page
```

### Frontend state

Use local React state for active clip/rating flow. Use backend as source of truth.

Session recovery behavior:

- On `/test/[sessionId]`, call `GET /sessions/{session_id}`.
- Render current index and next unrated clip from backend.
- Do not rely on localStorage for correctness.
- Optional localStorage can store `lastSessionId` for convenience only.

---

## 4.2 FastAPI Backend

Responsibilities:

- Create sessions.
- Select clip queues.
- Persist ratings.
- Complete sessions.
- Generate deterministic taste profiles.
- Serve results.
- Store feedback.

Recommended backend libraries:

- `fastapi`
- `uvicorn`
- `pydantic-settings`
- `sqlalchemy` or `sqlmodel`
- `asyncpg` or `psycopg`
- `alembic` if not relying only on Supabase migrations
- `pytest`
- `httpx` for API tests

MVP recommendation:

- Use SQLAlchemy 2.x with PostgreSQL.
- Keep Supabase as hosted Postgres + Storage, not as the only app logic layer.
- Avoid Row Level Security complexity initially if FastAPI uses service-role DB credentials server-side. Never expose service role key to frontend.

---

## 4.3 Supabase PostgreSQL

Responsibilities:

- Store audio clip metadata.
- Store sessions, ratings, profiles, feedback.

The DB schema from PRD should be implemented as Supabase migrations.

Core tables:

```text
audio_clips
taste_sessions
clip_ratings
taste_profiles
session_feedback
```

Recommended indexes:

```sql
create index idx_clip_ratings_session_id on clip_ratings(session_id);
create index idx_taste_sessions_share_token on taste_sessions(share_token);
create index idx_taste_profiles_session_id on taste_profiles(session_id);
create index idx_audio_clips_source_type on audio_clips(source_type);
create index idx_audio_clips_genre_tags on audio_clips using gin(genre_tags);
create index idx_audio_clips_mood_tags on audio_clips using gin(mood_tags);
create index idx_audio_clips_texture_tags on audio_clips using gin(texture_tags);
```

---

## 4.4 Supabase Storage

Responsibilities:

- Host 10-second audio clips.
- Provide public or signed URLs.

MVP option:

- Use a public bucket for beta clips if clips are rights-safe and non-sensitive.
- Store `audio_url` as public URL in `audio_clips`.

More controlled option:

- Use signed URLs generated by FastAPI.
- Store storage path instead of public URL.
- Slightly more secure but more complexity.

Recommendation for first beta:

> Use a public Supabase Storage bucket with rights-safe clips. Keep implementation simple.

---

## 5. Data Flow

## 5.1 Start Session Flow

```text
User clicks start
  → Next.js POST /sessions
  → FastAPI selects 36 clips
  → FastAPI creates taste_sessions row with clip_queue
  → FastAPI returns session_id
  → Next.js redirects to /test/{session_id}
```

### Clip queue selection requirements

The queue should be diverse across:

- BPM
- Energy
- Valence
- Organic/electronic
- Vocal type
- Major genre families
- Mood families
- Texture families

MVP algorithm:

1. Load eligible clips.
2. Stratify by broad buckets.
3. Randomly sample from each bucket.
4. Shuffle final queue.
5. Store queue in `taste_sessions.clip_queue`.

---

## 5.2 Rating Flow

```text
User hears clip
  → User swipes/rates
  → Next.js POST /sessions/{session_id}/ratings
  → FastAPI upserts clip_ratings row
  → FastAPI increments current_index if rating is valid for current clip
  → FastAPI returns next state
  → Next.js moves to next clip
```

Important rule:

- The backend should validate that the rated clip belongs to the session queue.
- Duplicate ratings should be deterministic: use `unique(session_id, clip_id)` and update existing row if needed.

---

## 5.3 Completion Flow

```text
User completes queue or reaches minimum valid signal
  → Next.js POST /sessions/{session_id}/complete
  → FastAPI loads session + ratings + clips
  → FastAPI computes taste profile
  → FastAPI creates taste_profiles row
  → FastAPI sets session status completed
  → FastAPI generates share_token
  → Next.js redirects to /results/{share_token}
```

---

## 5.4 Result Flow

```text
User opens /results/{share_token}
  → Next.js GET /results/{share_token}
  → FastAPI returns taste profile JSON
  → Next.js renders summary, map, keywords, recommendation groups
```

---

## 5.5 Feedback Flow

```text
User submits result feedback
  → Next.js POST /sessions/{session_id}/feedback
  → FastAPI inserts session_feedback row
  → Result page thanks user
```

---

## 6. API Contract v0.1

## 6.1 `POST /sessions`

Create anonymous taste session.

Request:

```json
{}
```

Response:

```json
{
  "session_id": "6a8c...",
  "clip_count": 36,
  "test_url": "/test/6a8c..."
}
```

Errors:

- `500` if not enough eligible clips exist.

---

## 6.2 `GET /sessions/{session_id}`

Return current session state.

Response:

```json
{
  "session_id": "6a8c...",
  "status": "started",
  "current_index": 5,
  "clip_count": 36,
  "completed_count": 5,
  "next_clip": {
    "id": "clip-uuid",
    "audio_url": "https://.../clip.mp3",
    "duration_seconds": 10
  }
}
```

Notes:

- Do not expose internal feature labels during the test. Avoid biasing the user.
- Result page can expose interpreted labels after completion.

---

## 6.3 `POST /sessions/{session_id}/ratings`

Submit or update rating.

Request:

```json
{
  "clip_id": "clip-uuid",
  "rating": "like",
  "listen_duration_ms": 8421
}
```

Response:

```json
{
  "ok": true,
  "current_index": 6,
  "clip_count": 36,
  "completed": false,
  "next_clip": {
    "id": "next-clip-uuid",
    "audio_url": "https://.../next.mp3",
    "duration_seconds": 10
  }
}
```

Validation:

- `rating` must be one of `love`, `like`, `dislike`, `skip`.
- `listen_duration_ms` must be `>= 0` and reasonably capped, e.g. `<= 60000`.
- `clip_id` must belong to the session queue.

---

## 6.4 `POST /sessions/{session_id}/complete`

Complete session and generate result.

Response:

```json
{
  "session_id": "6a8c...",
  "share_token": "safe-random-token",
  "result_url": "/results/safe-random-token"
}
```

Validation:

- Require enough ratings before completion, unless user has reached end of queue.
- MVP threshold: at least 24 non-skip ratings or 30 total ratings.

---

## 6.5 `GET /results/{share_token}`

Return result profile.

Response:

```json
{
  "session_id": "6a8c...",
  "summary_text": "당신은 ...",
  "top_traits": [
    {"label": "몽환적인 잔향", "score": 0.82, "description": "공간감이 큰 리버브 사운드"}
  ],
  "avoid_traits": [
    {"label": "강한 EDM 드롭", "score": -0.61}
  ],
  "search_keywords_ko": ["몽환적인 인디팝", "잔향 많은 여성 보컬"],
  "search_keywords_en": ["dreamy indie pop", "reverb-heavy female vocal"],
  "map_points": [
    {"clip_id": "...", "x": 0.2, "y": -0.4, "rating": "like"}
  ],
  "taste_center": {"x": 0.18, "y": -0.32},
  "recommendation_groups": [
    {
      "name": "Safe Zone",
      "description": "가장 안정적으로 맞을 가능성이 높은 방향",
      "keywords": ["dream pop", "bedroom pop"],
      "links": [
        {"label": "Spotify search", "url": "https://open.spotify.com/search/dream%20pop"},
        {"label": "YouTube search", "url": "https://www.youtube.com/results?search_query=dream+pop"}
      ]
    }
  ]
}
```

---

## 6.6 `POST /sessions/{session_id}/feedback`

Submit beta feedback.

Request:

```json
{
  "accuracy_score": 4,
  "learned_keywords": true,
  "wants_to_search": true,
  "test_length": "good",
  "free_text": "검색 키워드가 유용했다."
}
```

Response:

```json
{"ok": true}
```

---

## 7. Taste Analysis Service Design

File: `apps/api/app/services/taste_analysis.py`

### 7.1 Input

```python
ratings = [
    {
        "clip_id": "...",
        "rating": "love",
        "listen_duration_ms": 9500,
        "clip": {
            "bpm": 92,
            "energy": 0.35,
            "valence": 0.42,
            "danceability": 0.62,
            "acousticness": 0.30,
            "electronicness": 0.70,
            "organicness": 0.30,
            "vocal_type": "female",
            "genre_tags": ["dream_pop", "bedroom_pop"],
            "mood_tags": ["dreamy", "melancholic"],
            "texture_tags": ["reverb_heavy", "soft_synth"]
        }
    }
]
```

### 7.2 Rating weights

```python
RATING_WEIGHTS = {
    "love": 2.0,
    "like": 1.0,
    "skip": 0.0,
    "dislike": -1.0,
}
```

Optional listen-duration adjustment:

- If user rates before 2 seconds, reduce confidence.
- MVP can store this but not use it initially.

### 7.3 Numeric feature scoring

For features like BPM, energy, valence:

- Positive-weight clips contribute to preferred range.
- Negative-weight clips contribute to avoid range.
- Preferred range can be weighted percentile, not just average.

MVP simple calculation:

```text
preferred_bpm_min = 25th percentile of liked/loved BPM
preferred_bpm_max = 75th percentile of liked/loved BPM
preferred_energy_avg = weighted average of energy by positive weights
preferred_valence_avg = weighted average of valence by positive weights
```

### 7.4 Tag scoring

For tags:

```text
tag_score[tag] += rating_weight
```

Separate namespaces:

- genre
- mood
- texture
- instrument
- vocal

Top traits:

- Positive tags sorted by score.

Avoid traits:

- Negative tags sorted by score ascending.

### 7.5 Taste center

Map axes:

```text
x = electronicness - organicness
  - negative = organic
  - positive = electronic

y = energy * 2 - 1
  - negative = calm
  - positive = energetic
```

Taste center:

```text
weighted average of liked/loved clip coordinates
```

Do not include disliked clips in center. Use disliked clips only to show contrast.

### 7.6 Result copy generation

MVP should use deterministic template-based copy, not LLM-dependent generation.

Example template:

```text
당신은 {bpm_range} BPM 근처의 {energy_label} 음악에 강하게 반응했습니다.
특히 {top_mood}, {top_texture}, {top_vocal_or_instrument} 성향이 두드러집니다.
장르적으로는 {top_genres} 계열과 가깝고, {avoid_traits} 쪽에는 상대적으로 낮은 반응을 보였습니다.
```

Reason:

- Faster
- Cheaper
- Deterministic for tests
- Easier to debug in beta

LLM-based copy can be added later after result quality is validated.

---

## 8. Clip Selection Service Design

File: `apps/api/app/services/clip_selection.py`

Goal: Create a diverse 36-clip queue.

### 8.1 Eligibility

Clip must have:

- valid `audio_url`
- duration around 10 seconds
- at least one genre tag
- at least one mood tag
- numeric energy
- map coordinates or enough data to derive them

### 8.2 Diversity buckets

Recommended broad buckets:

```text
energy: low / mid / high
organic_electronic: organic / hybrid / electronic
vocal: none / male / female / mixed
valence: dark / neutral / bright
```

### 8.3 Queue algorithm v1

1. Query eligible clips.
2. Partition by buckets.
3. Sample roughly balanced counts.
4. Ensure no single genre family dominates more than 20–25% of queue.
5. Shuffle final order.
6. Store queue UUID list in `taste_sessions.clip_queue`.

### 8.4 Fallback

If library is small:

- Use weighted random sampling with diversity penalty.
- Log warning if diversity targets cannot be met.

---

## 9. Frontend Component Design

## 9.1 Landing Page

Main components:

```text
HeroSection
HowItWorks
StartTestButton
BetaPrivacyNote
```

## 9.2 Test Page

Main components:

```text
TasteTestPage
AudioCard
AudioPlayer
SwipeControls
ProgressBar
KeyboardShortcuts
```

Key behavior:

- Fetch session on mount.
- Load next clip audio.
- Track listen start time and listen duration.
- Submit rating.
- Optimistically animate card after backend success, not before, to avoid lost ratings.

## 9.3 Result Page

Main components:

```text
ResultPage
TasteSummary
TasteMap
TraitList
SearchKeywordChips
RecommendationGroups
ShareButton
FeedbackForm
```

## 9.4 Taste Map

Use scatter plot:

- x-axis: Organic → Electronic
- y-axis: Calm → Energetic
- loved: purple
- liked: blue
- disliked: gray/red
- taste center: large yellow or white marker

Avoid showing clip titles if clips are diagnostic samples. Instead use small anonymous points unless useful for explanation.

---

## 10. Environment Variables

Root `.env.example`:

```bash
# Frontend
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000

# Backend
DATABASE_URL=postgresql+psycopg://postgres:postgres@localhost:5432/music_taste
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_ROLE_KEY=replace-me
SUPABASE_STORAGE_BUCKET=audio-clips
CORS_ORIGINS=http://localhost:3000

# App
SESSION_CLIP_COUNT=36
MIN_TOTAL_RATINGS=30
MIN_NON_SKIP_RATINGS=24
```

Security rule:

- `SUPABASE_SERVICE_ROLE_KEY` must only exist in backend environment.
- Never prefix service keys with `NEXT_PUBLIC_`.

---

## 11. Deployment Architecture

MVP deployment options:

### Option A: Vercel + Render/Fly.io + Supabase

```text
Vercel: Next.js
Render/Fly.io/Railway: FastAPI
Supabase: PostgreSQL + Storage
```

Pros:

- Simple
- Common stack
- Good for beta

Cons:

- Cross-origin configuration required
- Two deployments to manage

### Option B: Single VPS + Supabase

```text
VPS: Next.js + FastAPI behind Caddy/Nginx
Supabase: PostgreSQL + Storage
```

Pros:

- Full control
- Easier custom background jobs later

Cons:

- More ops work

Recommendation for closed beta:

> Use Vercel for Next.js, Render/Fly.io for FastAPI, Supabase for DB/Storage.

---

## 12. Testing Strategy

## 12.1 Backend tests

Required tests:

- Taste analysis deterministic output
- Rating weight calculations
- Tag scoring
- BPM range calculation
- Taste center calculation
- Clip selection returns correct count
- Clip selection diversity constraints
- Session create API
- Rating submit API
- Complete session API
- Result read API

Example commands:

```bash
cd apps/api
pytest -q
```

## 12.2 Frontend tests

MVP minimum:

- Component tests for result rendering if test infra is available.
- Manual QA checklist for swipe/audio flows.

Recommended later:

- Playwright for end-to-end flow.

Critical E2E scenarios:

1. Start session → rate 36 clips → complete → result page.
2. Refresh test page mid-session → progress is restored.
3. Duplicate rating does not duplicate DB rows.
4. Result share link opens without login.
5. Feedback submission works.

---

## 13. Observability and Beta Analytics

MVP should log key events server-side:

- session_created
- clip_served
- rating_submitted
- session_completed
- result_viewed
- feedback_submitted
- audio_load_failed if frontend reports it

Minimum dashboard/export:

- Total sessions
- Completion rate
- Median ratings per session
- Median completion time
- Feedback accuracy average
- Top keywords generated
- Most liked/disliked clip tags

Do not overbuild analytics before first beta. A SQL export is enough.

---

## 14. Security and Privacy

### Anonymous sessions

- Use UUID session IDs.
- Use unguessable share tokens for public results.
- Do not collect emails in v0 unless beta logistics require it.

### CORS

FastAPI should allow only configured frontend origins.

### Abuse controls

Basic protections:

- Rate-limit session creation by IP if deployed publicly.
- Cap feedback length.
- Cap listen_duration_ms.
- Validate all enum values.

### Audio content

- Keep proof of license/source for each non-AI clip.
- Store `license` and `source_url` on `audio_clips`.

---

## 15. Future Extension Points

### Spotify/YouTube integration later

Potential future features:

- Generate Spotify search links from result keywords.
- Let user export search queries.
- Let user connect Spotify only after result page.
- Playlist creation only after policy and API feasibility are confirmed.

### ML/Embedding later

Potential future features:

- Use audio embeddings from rights-safe clips.
- Cluster clips with UMAP.
- Train ranking model only on licensed/internal data.
- Use LLM for more nuanced result copy after template baseline is validated.

### User accounts later

Potential future features:

- Save multiple taste profiles.
- Compare taste over time.
- Share profile cards.
- Follow friends or compare compatibility.

---

## 16. Key Engineering Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Core audio source | AI-generated + license-safe clips | Avoid Spotify/YouTube restrictions |
| Auth | Anonymous sessions | Lower friction for beta |
| Backend | FastAPI | Python-friendly analysis logic |
| Frontend | Next.js | Fast web MVP and deployment |
| DB | Supabase PostgreSQL | Managed DB + simple storage integration |
| Storage | Supabase Storage public bucket | Simple for rights-safe beta clips |
| Analysis | Deterministic scoring | Explainable and testable |
| Result copy | Template-based Korean copy | Deterministic, cheap, controllable |
| Map | 2D Organic/Electronic × Calm/Energetic | Easy to understand |

---

## 17. Architecture Risks

### Risk 1: Clip library quality is too low

If generated or royalty-free samples do not feel like real music, users may distrust the result.

Mitigation:

- Use a mixed library.
- Keep clips musically polished.
- Ask beta feedback about sample quality.

### Risk 2: Feature labels are inconsistent

Bad labels produce bad explanations.

Mitigation:

- Define a strict tagging taxonomy.
- Validate metadata with script.
- Manually review first 100–300 clips.

### Risk 3: 36 clips are too many

Users may drop before result.

Mitigation:

- Track completion rate.
- Allow early completion after minimum signal threshold.
- Test 24 vs 36 clip variants later.

### Risk 4: Map is visually interesting but not useful

Mitigation:

- Pair map with plain-language explanation.
- Ask direct feedback: “Was the map understandable?”

### Risk 5: External search recommendations feel weak

Mitigation:

- Generate high-quality keywords.
- Provide Korean + English terms.
- Group into Safe/Adjacent/Discovery zones.

---

## 18. Definition of Done for Architecture v0.1

Architecture v0.1 is sufficient when it enables an implementation plan that can define:

- Exact repo structure
- DB migrations
- Backend routers/services/repositories
- Frontend pages/components
- Analysis algorithm tests
- E2E beta flow
- Deployment path

This document intentionally avoids over-specifying advanced ML, user accounts, or platform integrations until after beta validation.
