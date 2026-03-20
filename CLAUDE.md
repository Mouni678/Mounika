# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Kanban Studio — a project management MVP with a single-board Kanban UI. The frontend is complete; the backend (FastAPI + SQLite) is planned but not yet implemented.

## Commands

All commands run from `frontend/`:

```bash
npm run dev           # Next.js dev server (localhost:3000)
npm run build         # Production build
npm run lint          # ESLint
npm run test:unit     # Vitest unit tests (run once)
npm run test:unit:watch  # Vitest watch mode
npm run test:e2e      # Playwright E2E tests (requires dev server or uses auto-start)
npm run test:all      # Unit + E2E
```

Run a single unit test file:
```bash
npx vitest run src/lib/kanban.test.ts
```

## Architecture

**Current state:** frontend-only (no backend connection).

### Frontend (`frontend/src/`)

- **`app/page.tsx`** — entry point, renders `KanbanBoard`
- **`components/KanbanBoard.tsx`** — root state owner; holds all board data (columns + cards), DnD context via `@dnd-kit`, column rename, card create/delete
- **`components/KanbanColumn.tsx`** / **`KanbanCard.tsx`** — presentational + droppable/draggable wrappers
- **`lib/kanban.ts`** — pure data types (`Board`, `Column`, `Card`) and `moveCard()` logic (same-column reorder + cross-column moves)

Data flows one way: `KanbanBoard` state → `KanbanColumn[]` → `KanbanCard[]`. All mutations live in `KanbanBoard`.

### Planned Backend (`backend/`)

FastAPI (Python) serving the Next.js static build at `/`. SQLite DB auto-created on first run. AI chat via OpenRouter (`OPENROUTER_API_KEY` env var, model `openai/gpt-oss-120b`). Packaged with Docker using `uv` for Python deps.

## Key Conventions (from AGENTS.md)

- No over-engineering — keep it simple
- No emojis in code or UI
- Use latest library versions
- Brand colors: Accent Yellow `#ecad0a`, Blue `#209dd7`, Purple `#753991`, Dark Navy `#032147`, Gray `#888888`
- TypeScript path alias: `@/*` → `src/*`
- Tests use Vitest + jsdom for unit tests, Playwright (Chromium only) for E2E
