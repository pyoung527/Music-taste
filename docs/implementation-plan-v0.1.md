# Music Taste Map MVP Implementation Plan v0.1

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Build a web MVP where users swipe through 10-second music clips and receive an explainable music taste map, search keywords, and recommendation directions.

**Architecture:** Monorepo with Next.js frontend in `apps/web`, FastAPI backend in `apps/api`, Supabase PostgreSQL migrations in `supabase/migrations`, and clip seed tooling in `scripts`. The backend is the source of truth for session state, ratings, analysis, results, and feedback. The frontend renders the test and result UX through REST APIs.

**Tech Stack:** Next.js, React, Tailwind CSS, Framer Motion, ECharts, FastAPI, SQLAlchemy, PostgreSQL, Supabase Storage, pytest, Playwright later.

---

## 0. Implementation Rules

- Follow PRD: `docs/prd-v0.1.md`.
- Follow architecture: `docs/architecture-v0.1.md`.
- Keep MVP deterministic and explainable.
- Do not integrate Spotify/YouTube playback for MVP core.
- Do not require login.
- Prefer small commits after each task group.
- Backend logic should be tested first where practical.
- If a real Supabase project is not yet configured, use local PostgreSQL-compatible development and keep migrations ready for Supabase.
- Before implementing user-facing frontend screens, follow `DESIGN.md` as the source of truth for visual identity, tokens, components, accessibility contrast, and UX tone.

---

## 1. Milestone Overview

1. Project scaffold
2. Database migrations and seed schema
3. FastAPI foundation
4. Clip selection and repositories
5. Backend API routes
6. Seed data and metadata tools
7. Design system and frontend token integration
8. Next.js frontend API client and types
9. Landing/test/result/feedback UX
10. Local end-to-end verification
11. Deployment preparation

---

# Milestone 1: Project Scaffold

## Task 1.1: Create monorepo directory structure

**Objective:** Create the expected project directories and baseline documentation files.

**Files:**
- Create: `apps/web/`
- Create: `apps/api/`
- Create: `supabase/migrations/`
- Create: `supabase/seed/`
- Create: `scripts/`
- Create: `.env.example`
- Create: `README.md`

**Steps:**

1. Create directories.
2. Add root `.gitignore`.
3. Add root README with setup overview.
4. Add `.env.example` with frontend/backend variables.

**Root `.env.example`:**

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

**Verification:**

```bash
find . -maxdepth 3 -type d | sort
```

Expected: directories above exist.

**Commit:**

```bash
git add .
git commit -m "chore: scaffold music taste mvp monorepo"
```

---

## Task 1.2: Scaffold FastAPI app

**Objective:** Create a runnable FastAPI backend skeleton.

**Files:**
- Create: `apps/api/pyproject.toml`
- Create: `apps/api/app/main.py`
- Create: `apps/api/app/core/config.py`
- Create: `apps/api/app/routers/health.py`
- Create: `apps/api/app/__init__.py`
- Create: `apps/api/app/core/__init__.py`
- Create: `apps/api/app/routers/__init__.py`

**Implementation notes:**

Use dependencies:

```toml
[project]
name = "music-taste-api"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
  "fastapi>=0.115",
  "uvicorn[standard]>=0.30",
  "pydantic-settings>=2.4",
  "sqlalchemy>=2.0",
  "psycopg[binary]>=3.2",
  "python-dotenv>=1.0",
]

[project.optional-dependencies]
dev = [
  "pytest>=8.0",
  "httpx>=0.27",
  "ruff>=0.6",
]
```

`main.py` should:

- create FastAPI app
- enable CORS from config
- include health router

**Verification:**

```bash
cd apps/api
uv sync --extra dev
uv run uvicorn app.main:app --host 0.0.0.0 --port 8000
curl http://localhost:8000/health
```

Expected:

```json
{"ok":true}
```

**Commit:**

```bash
git add apps/api
git commit -m "chore: scaffold fastapi backend"
```

---

## Task 1.3: Scaffold Next.js app

**Objective:** Create a runnable Next.js frontend skeleton.

**Files:**
- Create under `apps/web/` using Next.js App Router.
- Create: `apps/web/lib/api.ts`
- Create: `apps/web/lib/types.ts`

**Recommended command:**

```bash
cd apps
npx create-next-app@latest web --ts --tailwind --eslint --app --src-dir false --import-alias "@/*"
```

Install UI dependencies:

```bash
cd apps/web
npm install framer-motion echarts echarts-for-react lucide-react
```

**Verification:**

```bash
cd apps/web
npm run lint
npm run dev
```

Open `http://localhost:3000`.

**Commit:**

```bash
git add apps/web
git commit -m "chore: scaffold nextjs frontend"
```

---

# Milestone 2: Database Migrations

## Task 2.1: Add initial Supabase migration

**Objective:** Create all MVP tables and indexes.

**Files:**
- Create: `supabase/migrations/0001_initial_schema.sql`

**Migration content:**

Use the schema from PRD with tables:

- `audio_clips`
- `taste_sessions`
- `clip_ratings`
- `taste_profiles`
- `session_feedback`

Add indexes:

```sql
create index idx_clip_ratings_session_id on clip_ratings(session_id);
create index idx_taste_sessions_share_token on taste_sessions(share_token);
create index idx_taste_profiles_session_id on taste_profiles(session_id);
create index idx_audio_clips_source_type on audio_clips(source_type);
create index idx_audio_clips_genre_tags on audio_clips using gin(genre_tags);
create index idx_audio_clips_mood_tags on audio_clips using gin(mood_tags);
create index idx_audio_clips_texture_tags on audio_clips using gin(texture_tags);
```

**Verification:**

If Supabase CLI exists:

```bash
supabase db reset
```

Otherwise run migration against local Postgres manually.

**Commit:**

```bash
git add supabase/migrations/0001_initial_schema.sql
git commit -m "feat: add initial database schema"
```

---

## Task 2.2: Add SQLAlchemy DB setup

**Objective:** Enable backend database access.

**Files:**
- Create: `apps/api/app/core/db.py`
- Create: `apps/api/app/db_models.py`

**Implementation notes:**

- Use SQLAlchemy 2.x declarative models.
- Mirror migration schema.
- Use UUID columns.
- Use PostgreSQL ARRAY and JSONB types.
- Provide `get_session()` dependency.

**Verification:**

Create a small test that imports all models:

```bash
cd apps/api
uv run python - <<'PY'
from app.db_models import AudioClip, TasteSession, ClipRating, TasteProfile, SessionFeedback
print(AudioClip.__tablename__)
PY
```

Expected: `audio_clips`.

**Commit:**

```bash
git add apps/api/app/core/db.py apps/api/app/db_models.py
git commit -m "feat: add database models and session dependency"
```

---

# Milestone 3: Backend Schemas and Services

## Task 3.1: Add Pydantic API schemas

**Objective:** Define request and response shapes for API routes.

**Files:**
- Create: `apps/api/app/models/schemas.py`
- Create: `apps/api/app/models/__init__.py`

**Schemas:**

- `CreateSessionResponse`
- `ClipForTest`
- `SessionStateResponse`
- `RatingRequest`
- `RatingResponse`
- `CompleteSessionResponse`
- `TraitResult`
- `MapPoint`
- `TasteCenter`
- `RecommendationGroup`
- `ResultResponse`
- `FeedbackRequest`
- `OkResponse`

**Verification:**

```bash
cd apps/api
uv run python - <<'PY'
from app.models.schemas import RatingRequest
print(RatingRequest(clip_id='00000000-0000-0000-0000-000000000000', rating='like', listen_duration_ms=1000))
PY
```

Expected: object prints without validation error.

**Commit:**

```bash
git add apps/api/app/models
git commit -m "feat: add api schemas"
```

---

## Task 3.2: Implement taste analysis tests first

**Objective:** Specify deterministic taste analysis behavior.

**Files:**
- Create: `apps/api/app/tests/test_taste_analysis.py`
- Create: `apps/api/app/services/taste_analysis.py`
- Create: `apps/api/app/services/__init__.py`

**Test cases:**

1. `love` has double positive weight.
2. `dislike` creates avoid trait.
3. `skip` does not affect scores.
4. Preferred BPM range uses liked/loved clips only.
5. Taste center uses liked/loved clips only.
6. Search keywords include top genre/mood/texture combinations.

**Initial expected behavior:**

Given liked/loved dream pop clips and disliked aggressive EDM clips, output should include:

- top genre: `dream_pop`
- top mood: `dreamy`
- avoid trait: `aggressive`
- Korean keyword containing `몽환적인`
- English keyword containing `dreamy`

**Verification:**

```bash
cd apps/api
uv run pytest app/tests/test_taste_analysis.py -q
```

Expected initially: fail until implementation is added.

**Commit after failing tests if using strict TDD:**

```bash
git add apps/api/app/tests/test_taste_analysis.py apps/api/app/services/taste_analysis.py
git commit -m "test: specify taste analysis behavior"
```

---

## Task 3.3: Implement taste analysis service

**Objective:** Make taste analysis tests pass.

**Files:**
- Modify: `apps/api/app/services/taste_analysis.py`

**Implementation requirements:**

Expose:

```python
def analyze_taste(rated_clips: list[dict]) -> dict:
    ...
```

Return keys:

- `summary_text`
- `top_traits`
- `avoid_traits`
- `search_keywords_ko`
- `search_keywords_en`
- `map_points`
- `taste_center`
- `recommendation_groups`

Use rating weights:

```python
RATING_WEIGHTS = {
    "love": 2.0,
    "like": 1.0,
    "skip": 0.0,
    "dislike": -1.0,
}
```

**Verification:**

```bash
cd apps/api
uv run pytest app/tests/test_taste_analysis.py -q
```

Expected: all pass.

**Commit:**

```bash
git add apps/api/app/services/taste_analysis.py
git commit -m "feat: implement deterministic taste analysis"
```

---

## Task 3.4: Implement result copy templates

**Objective:** Keep Korean result copy deterministic and understandable.

**Files:**
- Create: `apps/api/app/services/result_copy.py`
- Modify: `apps/api/app/services/taste_analysis.py`
- Modify: `apps/api/app/tests/test_taste_analysis.py`

**Implementation requirements:**

- Map technical tags to Korean labels.
- Generate 2–4 sentence summary.
- Include plain-language descriptions for top traits.

Example mapping:

```python
TAG_LABELS_KO = {
    "dreamy": "몽환적인",
    "reverb_heavy": "잔향이 풍부한",
    "female_vocal": "부드러운 여성 보컬",
    "downtempo": "느린 템포의 다운템포",
}
```

**Verification:**

```bash
cd apps/api
uv run pytest app/tests/test_taste_analysis.py -q
```

Expected: summary contains readable Korean labels.

**Commit:**

```bash
git add apps/api/app/services/result_copy.py apps/api/app/services/taste_analysis.py apps/api/app/tests/test_taste_analysis.py
git commit -m "feat: add deterministic result copy templates"
```

---

# Milestone 4: Clip Selection and Repositories

## Task 4.1: Implement repository modules

**Objective:** Isolate database operations from routers.

**Files:**
- Create: `apps/api/app/repositories/clips.py`
- Create: `apps/api/app/repositories/sessions.py`
- Create: `apps/api/app/repositories/ratings.py`
- Create: `apps/api/app/repositories/profiles.py`
- Create: `apps/api/app/repositories/feedback.py`
- Create: `apps/api/app/repositories/__init__.py`

**Functions:**

- `list_eligible_clips(db)`
- `get_clips_by_ids(db, ids)`
- `create_session(db, clip_queue)`
- `get_session(db, session_id)`
- `advance_session_index(db, session_id, index)`
- `upsert_rating(db, session_id, clip_id, rating, listen_duration_ms)`
- `list_ratings_for_session(db, session_id)`
- `create_profile(db, session_id, profile)`
- `get_profile_by_share_token(db, share_token)`
- `create_feedback(db, session_id, feedback)`

**Verification:**

```bash
cd apps/api
uv run python -m compileall app
```

Expected: no syntax errors.

**Commit:**

```bash
git add apps/api/app/repositories
git commit -m "feat: add database repositories"
```

---

## Task 4.2: Implement clip selection tests

**Objective:** Define queue diversity and count behavior.

**Files:**
- Create: `apps/api/app/tests/test_clip_selection.py`
- Create: `apps/api/app/services/clip_selection.py`

**Tests:**

- Returns exactly requested count when enough clips exist.
- Does not return duplicate clip IDs.
- Includes low/mid/high energy if available.
- Includes organic/hybrid/electronic if available.
- Raises useful error if not enough eligible clips exist.

**Verification:**

```bash
cd apps/api
uv run pytest app/tests/test_clip_selection.py -q
```

Expected initially: fail until implementation.

**Commit:**

```bash
git add apps/api/app/tests/test_clip_selection.py apps/api/app/services/clip_selection.py
git commit -m "test: specify clip selection behavior"
```

---

## Task 4.3: Implement clip selection service

**Objective:** Build diverse clip queue selection.

**Files:**
- Modify: `apps/api/app/services/clip_selection.py`

**Implementation requirements:**

Expose:

```python
def select_clip_queue(clips: list[dict], count: int = 36, seed: int | None = None) -> list[str]:
    ...
```

Rules:

- Filter eligible clips.
- Avoid duplicates.
- Balance broad buckets when possible.
- Shuffle with deterministic seed in tests.

**Verification:**

```bash
cd apps/api
uv run pytest app/tests/test_clip_selection.py -q
```

Expected: all pass.

**Commit:**

```bash
git add apps/api/app/services/clip_selection.py
git commit -m "feat: implement diverse clip queue selection"
```

---

# Milestone 5: Backend API Routes

## Task 5.1: Implement sessions router tests

**Objective:** Specify session API behavior.

**Files:**
- Create: `apps/api/app/tests/test_sessions_api.py`
- Create: `apps/api/app/routers/sessions.py`

**Tests:**

- `POST /sessions` creates session.
- `GET /sessions/{id}` returns current next clip.
- `POST /sessions/{id}/ratings` stores rating and advances index.
- Duplicate rating does not create duplicate row.
- Invalid rating returns 422.
- Completing too early returns 400.

**Verification:**

```bash
cd apps/api
uv run pytest app/tests/test_sessions_api.py -q
```

Expected initially: fail until route implementation.

**Commit:**

```bash
git add apps/api/app/tests/test_sessions_api.py apps/api/app/routers/sessions.py
git commit -m "test: specify session api behavior"
```

---

## Task 5.2: Implement sessions router

**Objective:** Add session creation, state, rating, and completion endpoints.

**Files:**
- Modify: `apps/api/app/routers/sessions.py`
- Modify: `apps/api/app/main.py`
- Create: `apps/api/app/services/share_tokens.py`

**Endpoints:**

- `POST /sessions`
- `GET /sessions/{session_id}`
- `POST /sessions/{session_id}/ratings`
- `POST /sessions/{session_id}/complete`

**Verification:**

```bash
cd apps/api
uv run pytest app/tests/test_sessions_api.py -q
```

Expected: pass.

**Commit:**

```bash
git add apps/api/app/routers/sessions.py apps/api/app/main.py apps/api/app/services/share_tokens.py
git commit -m "feat: implement session api"
```

---

## Task 5.3: Implement results router

**Objective:** Serve public result by share token.

**Files:**
- Create: `apps/api/app/routers/results.py`
- Modify: `apps/api/app/main.py`
- Add tests to: `apps/api/app/tests/test_sessions_api.py` or new `test_results_api.py`

**Endpoint:**

- `GET /results/{share_token}`

**Verification:**

```bash
cd apps/api
uv run pytest app/tests -q
```

Expected: pass.

**Commit:**

```bash
git add apps/api/app/routers/results.py apps/api/app/main.py apps/api/app/tests
git commit -m "feat: add results api"
```

---

## Task 5.4: Implement feedback router

**Objective:** Collect beta feedback linked to session.

**Files:**
- Create: `apps/api/app/routers/feedback.py`
- Modify: `apps/api/app/main.py`
- Add tests to: `apps/api/app/tests/test_feedback_api.py`

**Endpoint:**

- `POST /sessions/{session_id}/feedback`

**Verification:**

```bash
cd apps/api
uv run pytest app/tests -q
```

Expected: pass.

**Commit:**

```bash
git add apps/api/app/routers/feedback.py apps/api/app/tests/test_feedback_api.py apps/api/app/main.py
git commit -m "feat: add feedback api"
```

---

# Milestone 6: Seed Data and Metadata Tools

## Task 6.1: Define clip metadata CSV format

**Objective:** Create seed file format for initial clip library.

**Files:**
- Create: `supabase/seed/audio_clips_seed.csv`
- Create: `docs/clip-taxonomy-v0.1.md`

**CSV columns:**

```csv
title,audio_url,source_type,duration_seconds,bpm,energy,valence,danceability,acousticness,electronicness,organicness,vocal_type,instrument_tags,genre_tags,mood_tags,texture_tags,map_x,map_y,license,source_url,generation_prompt
```

For array columns, use pipe-separated values in CSV:

```text
dream_pop|bedroom_pop
```

**Verification:**

Manual read of file and taxonomy doc.

**Commit:**

```bash
git add supabase/seed/audio_clips_seed.csv docs/clip-taxonomy-v0.1.md
git commit -m "docs: define clip metadata taxonomy and seed format"
```

---

## Task 6.2: Implement metadata validation script

**Objective:** Catch bad clip metadata before seeding.

**Files:**
- Create: `scripts/validate_clip_metadata.py`

**Validation:**

- required fields present
- numeric fields in valid ranges
- duration is 8–15 seconds
- source_type is allowed enum
- at least one genre/mood/texture tag
- map_x and map_y are between -1 and 1

**Verification:**

```bash
python3 scripts/validate_clip_metadata.py supabase/seed/audio_clips_seed.csv
```

Expected: `OK` or clear errors.

**Commit:**

```bash
git add scripts/validate_clip_metadata.py
git commit -m "feat: add clip metadata validation script"
```

---

## Task 6.3: Implement seed script

**Objective:** Load seed clip metadata into PostgreSQL.

**Files:**
- Create: `scripts/seed_clips.py`

**Behavior:**

- Read CSV.
- Parse pipe-separated array columns.
- Upsert clips by title or source_url for MVP.
- Print inserted/updated counts.

**Verification:**

```bash
python3 scripts/validate_clip_metadata.py supabase/seed/audio_clips_seed.csv
python3 scripts/seed_clips.py supabase/seed/audio_clips_seed.csv
```

Expected: no validation errors; seed counts printed.

**Commit:**

```bash
git add scripts/seed_clips.py
git commit -m "feat: add audio clip seed script"
```

---

# Milestone 7: Design System and Frontend Token Integration

## Task 7.1: Define product design system

**Objective:** Establish the visual identity, UI principles, and machine-readable design tokens before user-facing frontend implementation.

**Files:**
- Create: `DESIGN.md`
- Create: `apps/web/design.theme.json`
- Create: `apps/web/tokens.dtcg.json`

**Design direction:**

- Warm, nocturnal, tactile listening-room feel.
- Light landing/result pages with focused dark test cards.
- Violet primary action, orange warmth/accent, green/red rating feedback.
- Korean-first, ordinary-listener-friendly copy.
- Mobile-first test flow with large touch targets.

**Verification:**

```bash
npx -y @google/design.md lint DESIGN.md
npx -y @google/design.md export --format tailwind DESIGN.md > apps/web/design.theme.json
npx -y @google/design.md export --format dtcg DESIGN.md > apps/web/tokens.dtcg.json
```

Expected: no lint errors. WCAG contrast warnings must be fixed before UI implementation; unused-token warnings are acceptable for MVP if tokens are documented and expected to be used in later components.

**Commit:**

```bash
git add DESIGN.md apps/web/design.theme.json apps/web/tokens.dtcg.json docs/implementation-plan-v0.1.md
git commit -m "docs: define design system"
```

---

## Task 7.2: Wire design tokens into Tailwind v4 globals

**Objective:** Make frontend styling use the design system as CSS variables and Tailwind theme tokens.

**Files:**
- Modify: `apps/web/app/globals.css`

**Implementation notes:**

- Keep Tailwind v4 CSS-first configuration.
- Replace default `--background` / `--foreground` tokens with DESIGN.md-aligned variables.
- Add reusable variables for surfaces, borders, rating colors, shadows, and radii.
- Respect `prefers-color-scheme` but do not let it override the explicit test-card dark surface decisions.

**Verification:**

```bash
cd apps/web
npm run lint
npm run build
```

Expected: pass.

**Commit:**

```bash
git add apps/web/app/globals.css
git commit -m "style: add design tokens to frontend globals"
```

---

# Milestone 8: Frontend API Client and Types

## Task 8.1: Add frontend API types

**Objective:** Mirror backend response types in TypeScript.

**Files:**
- Modify: `apps/web/lib/types.ts`

**Types:**

- `ClipForTest`
- `SessionStateResponse`
- `CreateSessionResponse`
- `RatingValue`
- `RatingResponse`
- `ResultResponse`
- `FeedbackRequest`

**Verification:**

```bash
cd apps/web
npm run lint
```

Expected: pass.

**Commit:**

```bash
git add apps/web/lib/types.ts
git commit -m "feat: add frontend api types"
```

---

## Task 8.2: Add frontend API client

**Objective:** Centralize REST calls from frontend.

**Files:**
- Modify: `apps/web/lib/api.ts`

**Functions:**

- `createSession()`
- `getSession(sessionId)`
- `submitRating(sessionId, request)`
- `completeSession(sessionId)`
- `getResult(shareToken)`
- `submitFeedback(sessionId, request)`

**Verification:**

```bash
cd apps/web
npm run lint
```

Expected: pass.

**Commit:**

```bash
git add apps/web/lib/api.ts
git commit -m "feat: add frontend api client"
```

---

# Milestone 9: Frontend UX

## Task 9.1: Implement landing page

**Objective:** Let users understand product and start a session.

**Files:**
- Modify: `apps/web/app/page.tsx`
- Create: `apps/web/components/StartTestButton.tsx`

**Behavior:**

- Show value proposition in Korean.
- CTA calls `createSession()`.
- Redirect to `/test/{sessionId}`.

**Verification:**

```bash
cd apps/web
npm run lint
npm run dev
```

Manual: click CTA and see request to backend.

**Commit:**

```bash
git add apps/web/app/page.tsx apps/web/components/StartTestButton.tsx
git commit -m "feat: add landing page and start flow"
```

---

## Task 9.2: Implement audio player component

**Objective:** Provide reliable 10-second clip playback controls.

**Files:**
- Create: `apps/web/components/audio/AudioPlayer.tsx`
- Create: `apps/web/lib/audio.ts`

**Behavior:**

- Render play/pause/replay.
- Track listen duration in ms.
- Stop playback on clip change.
- Handle load/play errors.

**Verification:**

Manual with sample audio URL.

**Commit:**

```bash
git add apps/web/components/audio apps/web/lib/audio.ts
git commit -m "feat: add audio player component"
```

---

## Task 9.3: Implement test page shell

**Objective:** Fetch and display current test session.

**Files:**
- Create: `apps/web/app/test/[sessionId]/page.tsx`
- Create: `apps/web/components/taste-test/TasteTestPage.tsx`
- Create: `apps/web/components/taste-test/ProgressBar.tsx`

**Behavior:**

- Load session state.
- Show progress.
- Show loading/error states.
- Render current clip audio player.

**Verification:**

Manual: navigate to `/test/{sessionId}` and see current clip.

**Commit:**

```bash
git add apps/web/app/test apps/web/components/taste-test
git commit -m "feat: add taste test page shell"
```

---

## Task 9.4: Implement rating controls and swipe animation

**Objective:** Let users rate clips with buttons and swipe-like interaction.

**Files:**
- Create: `apps/web/components/taste-test/SwipeControls.tsx`
- Create: `apps/web/components/taste-test/AudioCard.tsx`
- Modify: `apps/web/components/taste-test/TasteTestPage.tsx`

**Behavior:**

- Buttons: dislike, skip, like, love.
- Framer Motion drag gestures.
- Submit rating to backend.
- Advance to next clip only after backend success.
- On final clip, call complete endpoint and redirect to result.

**Verification:**

Manual full session with small seeded queue.

**Commit:**

```bash
git add apps/web/components/taste-test
git commit -m "feat: add rating controls and swipe flow"
```

---

## Task 9.5: Implement result page

**Objective:** Render taste summary, traits, keywords, and recommendation groups.

**Files:**
- Create: `apps/web/app/results/[shareToken]/page.tsx`
- Create: `apps/web/components/results/TasteSummary.tsx`
- Create: `apps/web/components/results/TraitList.tsx`
- Create: `apps/web/components/results/SearchKeywordChips.tsx`
- Create: `apps/web/components/results/RecommendationGroups.tsx`

**Behavior:**

- Fetch result by share token.
- Render Korean result summary.
- Show top/avoid traits.
- Render Korean/English keyword chips.
- Render Spotify/YouTube search links from backend response.

**Verification:**

Manual: open result URL from completed session.

**Commit:**

```bash
git add apps/web/app/results apps/web/components/results
git commit -m "feat: add result page"
```

---

## Task 9.6: Implement taste map component

**Objective:** Visualize liked/disliked clips and taste center.

**Files:**
- Create: `apps/web/components/taste-map/TasteMap.tsx`
- Modify: `apps/web/components/results/TasteSummary.tsx` or result page composition

**Behavior:**

- ECharts scatter plot.
- X-axis: Organic → Electronic.
- Y-axis: Calm → Energetic.
- Color by rating.
- Larger marker for taste center.

**Verification:**

Manual: result page shows map with axis labels and points.

**Commit:**

```bash
git add apps/web/components/taste-map apps/web/components/results apps/web/app/results
git commit -m "feat: add taste map visualization"
```

---

## Task 9.7: Implement feedback form

**Objective:** Collect beta feedback from result page.

**Files:**
- Create: `apps/web/components/feedback/FeedbackForm.tsx`
- Modify: `apps/web/app/results/[shareToken]/page.tsx`

**Behavior:**

- 1–5 accuracy score.
- learned keywords yes/no.
- wants to search yes/no.
- test length selection.
- free text.
- Submit to backend.

**Verification:**

Manual: submit feedback and verify DB row.

**Commit:**

```bash
git add apps/web/components/feedback apps/web/app/results
git commit -m "feat: add beta feedback form"
```

---

# Milestone 10: Local E2E and QA

## Task 10.1: Add developer run instructions

**Objective:** Make local development reproducible.

**Files:**
- Modify: `README.md`

**Include:**

- prerequisites
- env setup
- backend run
- frontend run
- migration/seed steps
- common troubleshooting

**Verification:**

Follow README from a clean shell.

**Commit:**

```bash
git add README.md
git commit -m "docs: add local development instructions"
```

---

## Task 10.2: Run backend test suite

**Objective:** Verify backend correctness.

**Command:**

```bash
cd apps/api
uv run pytest -q
```

**Expected:** all tests pass.

If tests fail, fix before proceeding.

**Commit:**

```bash
git add apps/api
git commit -m "test: stabilize backend test suite"
```

Only commit if changes were needed.

---

## Task 10.3: Run frontend lint/build

**Objective:** Verify frontend compiles.

**Commands:**

```bash
cd apps/web
npm run lint
npm run build
```

**Expected:** both pass.

If build fails, fix before proceeding.

**Commit:**

```bash
git add apps/web
git commit -m "fix: stabilize frontend build"
```

Only commit if changes were needed.

---

## Task 10.4: Manual full-flow QA

**Objective:** Verify MVP beta journey end to end.

**Checklist:**

- [ ] Landing loads.
- [ ] Start button creates session.
- [ ] Test page loads clip.
- [ ] Audio play/pause/replay works.
- [ ] Like/dislike/skip/love all submit successfully.
- [ ] Refresh mid-test restores current progress.
- [ ] Completing test redirects to result.
- [ ] Result summary renders.
- [ ] Taste map renders.
- [ ] Keyword links work.
- [ ] Feedback submits.
- [ ] Result share URL opens in private/incognito window.

**Output:**

Create QA notes:

- `docs/qa/manual-qa-v0.1.md`

**Commit:**

```bash
git add docs/qa/manual-qa-v0.1.md
git commit -m "test: add manual qa results for mvp flow"
```

---

# Milestone 11: Deployment Preparation

## Task 11.1: Add deployment docs

**Objective:** Prepare Vercel + Render/Fly.io + Supabase deployment.

**Files:**
- Create: `docs/deployment-v0.1.md`

**Include:**

- Supabase project setup
- Storage bucket setup
- Migration application
- Backend environment variables
- Frontend environment variables
- CORS configuration
- Smoke test commands

**Commit:**

```bash
git add docs/deployment-v0.1.md
git commit -m "docs: add deployment guide"
```

---

## Task 11.2: Add production smoke checklist

**Objective:** Define minimal checks after deployment.

**Files:**
- Create: `docs/qa/production-smoke-v0.1.md`

**Checklist:**

- [ ] `GET /health` returns ok.
- [ ] Landing page loads.
- [ ] Session creation works.
- [ ] Audio URL loads from deployed frontend.
- [ ] Result page opens by share token.
- [ ] Feedback insert works.
- [ ] CORS blocks unexpected origins.

**Commit:**

```bash
git add docs/qa/production-smoke-v0.1.md
git commit -m "test: add production smoke checklist"
```

---

## Final MVP Definition of Done

The implementation is MVP-ready when:

- [ ] `docs/prd-v0.1.md` exists.
- [ ] `docs/architecture-v0.1.md` exists.
- [ ] `docs/implementation-plan-v0.1.md` exists.
- [ ] Backend health/session/rating/result/feedback APIs work.
- [ ] Backend tests pass.
- [ ] At least 80 clip metadata rows are seeded.
- [ ] Audio clips are accessible from storage/CDN.
- [ ] Frontend full user flow works without login.
- [ ] Result page includes summary, traits, taste map, keywords, recommendation groups, and feedback.
- [ ] Share URL works anonymously.
- [ ] Deployment guide and smoke checklist exist.
- [ ] 50-person beta can start.

---

## Suggested Implementation Order

For fastest useful progress:

1. Tasks 1.1–1.3: scaffold
2. Tasks 2.1–2.2: DB
3. Tasks 3.2–3.4: analysis core
4. Tasks 4.2–4.3: clip selection
5. Tasks 5.1–5.4: backend API
6. Tasks 7.1–8.7: frontend
7. Tasks 6.1–6.3: seed real clips in parallel
8. Tasks 9.1–9.4: QA
9. Tasks 10.1–10.2: deploy

Do not spend time on Spotify/YouTube OAuth, playlist creation, user accounts, or advanced ML before beta feedback validates the core taste-analysis value.
