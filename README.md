# Music Taste Map MVP

Web MVP for discovering and explaining a listener's music taste through 10-second clip ratings.

## Stack

- `apps/web`: Next.js frontend
- `apps/api`: FastAPI backend
- `supabase/migrations`: PostgreSQL/Supabase schema migrations
- `supabase/seed`: seed metadata for diagnostic audio clips
- `scripts`: metadata validation and seed utilities
- `docs`: PRD, architecture, and implementation plan

## Current Docs

- `docs/prd-v0.1.md`
- `docs/architecture-v0.1.md`
- `docs/implementation-plan-v0.1.md`
- `DESIGN.md`

## Local Development

### Backend

```bash
cd apps/api
uv sync --extra dev
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Useful backend checks:

```bash
cd apps/api
uv run pytest -q
uv run ruff check .
```

Current API routes:

- `GET /health`
- `POST /sessions`
- `GET /sessions/{session_id}`
- `POST /sessions/{session_id}/ratings`
- `POST /sessions/{session_id}/complete`
- `GET /results/{share_token}`
- `POST /feedback`

### Frontend

```bash
cd apps/web
npm install
npm run dev
```

Useful frontend checks:

```bash
cd apps/web
npm run lint
npm run build
```

Expected local URLs:

- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- Backend OpenAPI: http://localhost:8000/docs

## Clip Catalog Workflow

`supabase/seed/audio_clips_seed.csv` lists 40 AI-generation targets. The current `audio_url` values use `pending://...` placeholders so generated clips can be uploaded later and replaced with Supabase Storage/CDN URLs.

Validate metadata before importing/uploading:

```bash
python scripts/validate_clip_metadata.py supabase/seed/audio_clips_seed.csv
```

Expected output:

```text
40 valid clips in supabase/seed/audio_clips_seed.csv
```

## MVP Principle

The MVP uses AI-generated, internal, royalty-free, or Creative Commons 10-second clips for taste diagnosis. Spotify/YouTube integrations are intentionally not part of the core playback/analysis path.

## Current Limitations

- Frontend product screens are not implemented yet; `apps/web/app/page.tsx` is still scaffold content.
- Repository integration tests use mocked repositories; a live PostgreSQL/Supabase integration test pass should be added before beta.
- Seed clips are prompts/metadata only until Young generates audio externally and uploads final URLs.
