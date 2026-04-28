# music-taste-mvp Review and Next Implementation Plan

> **For Hermes:** Use subagent-driven-development or a focused Codex implementation loop task-by-task. Stop after planning until Young approves implementation.

**Run ID:** `20260428-165613`

**Goal:** Move `music-taste-mvp` from scaffold + schema into a testable backend MVP slice that can create sessions, select clips, accept ratings, complete analysis, and expose results/feedback APIs.

**Architecture:** Keep FastAPI as the source of truth. Add Pydantic schemas, repository/service layers, deterministic taste analysis, and API routers behind tests. Frontend implementation should follow only after backend contracts are stable.

**Tech Stack:** FastAPI, SQLAlchemy 2, PostgreSQL/Supabase schema, pytest/httpx, Next.js 16 later.

---

## Review Snapshot

### Current status

- Docs exist and are strong: `docs/prd-v0.1.md`, `docs/architecture-v0.1.md`, `docs/implementation-plan-v0.1.md`, `DESIGN.md`.
- Database migration exists: `supabase/migrations/0001_initial_schema.sql`.
- SQLAlchemy models exist: `apps/api/app/db_models.py`.
- FastAPI currently exposes only `/health`.
- Frontend currently builds, but landing page is still create-next-app boilerplate.
- Backend lint passes. Backend pytest currently exits with no tests found.
- Frontend lint/build pass.

### Key risks

1. **No MVP runtime flow yet:** sessions, ratings, results, feedback APIs missing.
2. **No backend tests:** pytest configured but `app/tests` absent.
3. **No seed clip data/tooling:** product quality depends on the clip catalog.
4. **Frontend not product-aligned yet:** `apps/web/app/page.tsx` is still Next.js boilerplate.
5. **Config placeholders can boot in non-dev environments:** production validation needed later.

---

## Recommended Scope for Next Implementation Approval

Implement **Backend MVP Foundation Slice** only:

1. API schemas
2. Repository modules
3. Deterministic clip selection
4. Deterministic taste analysis
5. Session/rating/result/feedback routers
6. Minimal seed CSV + validator
7. Tests for the above
8. README updates for backend local setup

Do **not** implement frontend product screens in the same slice. The frontend should be a separate approved slice after backend contracts are stable.

---

## Task Pack A — Backend MVP Foundation

### Task A1: Create backend test package and test database strategy

**Objective:** Make pytest return success/failure meaningfully and define dependency override approach.

**Files:**
- Create: `apps/api/app/tests/__init__.py`
- Create: `apps/api/app/tests/conftest.py`

**Steps:**
1. Add pytest fixtures for a temporary SQLite or PostgreSQL-compatible test session.
2. Prefer PostgreSQL for ARRAY/JSONB fidelity if local DB is available; otherwise use service-level unit tests that avoid DB-specific DDL first.
3. Add a smoke test placeholder only if it validates real behavior, not empty pass.

**Verification:**
```bash
cd apps/api
uv run pytest -q
```
Expected: pytest runs at least one real test or the added service tests from later tasks.

**Commit:**
```bash
git add apps/api/app/tests
git commit -m "test: add backend test foundation"
```

### Task A2: Add Pydantic API schemas

**Objective:** Define stable request/response contracts matching frontend `lib/types.ts` and architecture docs.

**Files:**
- Create: `apps/api/app/models/__init__.py`
- Create: `apps/api/app/models/schemas.py`
- Test: `apps/api/app/tests/test_schemas.py`

**Schemas:**
- `RatingValue`
- `SessionStatus`
- `ClipForTest`
- `CreateSessionResponse`
- `SessionStateResponse`
- `RatingRequest`
- `RatingResponse`
- `CompleteSessionResponse`
- `TasteProfileResponse`
- `FeedbackRequest`
- `FeedbackResponse`

**Verification:**
```bash
cd apps/api
uv run pytest app/tests/test_schemas.py -q
uv run ruff check .
```

**Commit:**
```bash
git add apps/api/app/models apps/api/app/tests/test_schemas.py
git commit -m "feat: add api schemas"
```

### Task A3: Implement deterministic taste analysis service with tests first

**Objective:** Convert clip features + ratings into explainable profile output.

**Files:**
- Create: `apps/api/app/services/__init__.py`
- Create: `apps/api/app/services/taste_analysis.py`
- Test: `apps/api/app/tests/test_taste_analysis.py`

**Rules:**
- Rating weights: `love=2`, `like=1`, `skip=0`, `dislike=-1`.
- Aggregate numeric traits: energy, valence, danceability, acousticness, electronicness, organicness.
- Aggregate tag traits from genre/mood/texture/instrument tags.
- Produce Korean and English keywords using deterministic templates.
- No external AI/ML calls.

**Verification:**
```bash
cd apps/api
uv run pytest app/tests/test_taste_analysis.py -q
uv run ruff check .
```

**Commit:**
```bash
git add apps/api/app/services/taste_analysis.py apps/api/app/tests/test_taste_analysis.py
git commit -m "feat: add deterministic taste analysis"
```

### Task A4: Implement clip selection service with tests first

**Objective:** Select a diverse queue of clips for a new session.

**Files:**
- Create: `apps/api/app/services/clip_selection.py`
- Test: `apps/api/app/tests/test_clip_selection.py`

**Rules:**
- Default count from settings: 36.
- Prefer diversity across `genre_tags`, `mood_tags`, and `texture_tags`.
- Deterministic enough for tests: accept an optional seed/random object.
- If catalog smaller than requested, return all available clips without duplicates.

**Verification:**
```bash
cd apps/api
uv run pytest app/tests/test_clip_selection.py -q
uv run ruff check .
```

**Commit:**
```bash
git add apps/api/app/services/clip_selection.py apps/api/app/tests/test_clip_selection.py
git commit -m "feat: add clip selection service"
```

### Task A5: Add repository modules

**Objective:** Isolate SQLAlchemy DB operations from routers/services.

**Files:**
- Create: `apps/api/app/repositories/__init__.py`
- Create: `apps/api/app/repositories/clips.py`
- Create: `apps/api/app/repositories/sessions.py`
- Create: `apps/api/app/repositories/ratings.py`
- Create: `apps/api/app/repositories/profiles.py`
- Create: `apps/api/app/repositories/feedback.py`

**Required behaviors:**
- Fetch active clips.
- Create taste session with clip queue.
- Get session by id.
- Upsert rating by `(session_id, clip_id)`.
- Update `current_index` deterministically.
- Save/get taste profile.
- Save feedback.

**Verification:**
```bash
cd apps/api
uv run ruff check .
```
Add DB integration tests if test DB strategy is confirmed.

**Commit:**
```bash
git add apps/api/app/repositories
git commit -m "feat: add repository layer"
```

### Task A6: Implement sessions router tests first

**Objective:** Lock API behavior for session creation, recovery, rating, and completion.

**Files:**
- Create: `apps/api/app/tests/test_sessions_api.py`

**Test cases:**
- `POST /sessions` creates session and returns `session_id`, `clip_count`.
- `GET /sessions/{session_id}` returns current index and next clip.
- `POST /sessions/{session_id}/ratings` validates clip belongs to queue.
- Duplicate rating overwrites deterministically or returns deterministic state.
- `POST /sessions/{session_id}/complete` creates profile and share token when minimum signal met.

**Verification:**
```bash
cd apps/api
uv run pytest app/tests/test_sessions_api.py -q
```
Expected initially: FAIL until Task A7 implementation.

### Task A7: Implement sessions router

**Objective:** Make session flow API tests pass.

**Files:**
- Create: `apps/api/app/routers/sessions.py`
- Modify: `apps/api/app/main.py`

**Routes:**
- `POST /sessions`
- `GET /sessions/{session_id}`
- `POST /sessions/{session_id}/ratings`
- `POST /sessions/{session_id}/complete`

**Verification:**
```bash
cd apps/api
uv run pytest app/tests/test_sessions_api.py -q
uv run ruff check .
```

**Commit:**
```bash
git add apps/api/app/routers/sessions.py apps/api/app/main.py apps/api/app/tests/test_sessions_api.py
git commit -m "feat: add session flow api"
```

### Task A8: Implement results and feedback routers

**Objective:** Serve completed profiles and collect beta feedback.

**Files:**
- Create: `apps/api/app/routers/results.py`
- Create: `apps/api/app/routers/feedback.py`
- Create: `apps/api/app/tests/test_results_feedback_api.py`
- Modify: `apps/api/app/main.py`

**Routes:**
- `GET /results/{share_token}`
- `POST /feedback`

**Verification:**
```bash
cd apps/api
uv run pytest app/tests/test_results_feedback_api.py -q
uv run ruff check .
```

**Commit:**
```bash
git add apps/api/app/routers/results.py apps/api/app/routers/feedback.py apps/api/app/tests/test_results_feedback_api.py apps/api/app/main.py
git commit -m "feat: add results and feedback api"
```

### Task A9: Add seed CSV and validator

**Objective:** Establish a concrete clip catalog contract before frontend UX depends on it.

**Files:**
- Create: `supabase/seed/audio_clips_seed.csv`
- Create: `scripts/validate_clip_metadata.py`

**Minimum columns:**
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
- `license`
- `source_url`
- `generation_prompt`

**Verification:**
```bash
python scripts/validate_clip_metadata.py supabase/seed/audio_clips_seed.csv
```
Expected: valid row count, no missing required fields, numeric ranges validated.

**Commit:**
```bash
git add supabase/seed/audio_clips_seed.csv scripts/validate_clip_metadata.py
git commit -m "feat: add clip seed metadata validation"
```

### Task A10: Update backend README/setup docs

**Objective:** Make local development reproducible.

**Files:**
- Modify: `README.md`
- Optionally create: `apps/api/README.md`

**Include:**
- Backend setup commands
- Frontend setup commands
- Env variables
- Test/lint commands
- Known current limitations

**Verification:**
```bash
cd apps/api && uv run ruff check . && uv run pytest -q
cd ../web && npm run lint && npm run build
```

**Commit:**
```bash
git add README.md apps/api/README.md
git commit -m "docs: update local development setup"
```

---

## Acceptance Criteria for This Slice

- `uv run pytest -q` in `apps/api` exits 0.
- `uv run ruff check .` in `apps/api` exits 0.
- OpenAPI docs include session/result/feedback routes.
- API can complete a synthetic session using seed/test clips.
- No external AI/Spotify/YouTube calls are used in core flow.
- `npm run lint && npm run build` in `apps/web` remains passing.
- Working tree is clean after commits, unless Young asks not to commit.

---

## Recommended Execution Mode

Because delegation API is currently unavailable (`delegation.api_key` missing), use local focused implementation loops in this repo. If delegation is restored, use one subagent per task with independent review.

Implementation must not begin until Young explicitly approves this scope.
