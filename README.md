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

## Local Development

Backend and frontend setup will be added as the implementation progresses.

Expected local URLs:

- Frontend: http://localhost:3000
- Backend: http://localhost:8000

## MVP Principle

The MVP uses AI-generated, internal, royalty-free, or Creative Commons 10-second clips for taste diagnosis. Spotify/YouTube integrations are intentionally not part of the core playback/analysis path.
