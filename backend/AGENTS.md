# Backend

FastAPI (Python 3.11+) serving both the API and the Next.js static export.

## Package layout

```
backend/
├── app/
│   ├── main.py          # FastAPI app, lifespan, CORS, router registration, static mount
│   ├── config.py        # All settings read from env vars with defaults
│   ├── database.py      # SQLite connection, get_db() dependency, init_db()
│   ├── models.py        # Pydantic request/response models
│   ├── auth.py          # JWT helpers + POST /api/auth/login
│   ├── routers/
│   │   ├── board.py     # GET /api/board, PATCH /api/columns/{id}
│   │   ├── cards.py     # POST/PATCH/DELETE /api/cards, POST /api/cards/{id}/move
│   │   └── chat.py      # POST /api/chat
│   └── services/
│       ├── board.py     # DB query helpers shared across routers
│       └── chat.py      # OpenRouter AI client, tool execution loop
├── tests/
│   ├── conftest.py      # TestClient fixture with isolated temp DB per test
│   ├── test_auth.py
│   ├── test_board.py
│   ├── test_cards.py
│   └── test_chat.py
├── run.py               # Entry point: uvicorn app.main:app
└── pyproject.toml       # uv-managed dependencies
```

## API routes

| Method | Path | Description |
|--------|------|-------------|
| POST | /api/auth/login | Exchange credentials for JWT |
| GET | /api/board | Full board state (columns + cards) |
| PATCH | /api/columns/{id} | Rename a column |
| POST | /api/cards | Create a card |
| PATCH | /api/cards/{id} | Update card title / details |
| DELETE | /api/cards/{id} | Delete a card |
| POST | /api/cards/{id}/move | Move card to column at position |
| POST | /api/chat | AI chat; may create/move/update/delete cards as side-effects |

## Database schema

SQLite, auto-created at `DB_PATH` (default `kanban.db`) on first run.

```sql
users   (id, username UNIQUE, password)
boards  (id, user_id → users.id)
columns (id TEXT PK, board_id → boards.id, title, position)
cards   (id TEXT PK, column_id → columns.id, title, details, position)
```

One board per user. Board and default columns are seeded for the hardcoded user on first run.

## Auth

JWT (HS256). MVP credentials are hardcoded: `user` / `password`. Pass the token as
`Authorization: Bearer <token>` on every API request except `/api/auth/login`.

## AI chat

Uses OpenRouter (`OPENROUTER_API_KEY` env var, model `openai/gpt-oss-120b`).
The chat endpoint runs an agentic tool-call loop: the model may call `create_card`,
`move_card`, `update_card`, or `delete_card` before returning its final text reply.

## Running locally (without Docker)

```bash
cd backend
uv sync --extra dev
uv run python run.py       # API at http://localhost:8000
uv run pytest              # Run tests
```

## Environment variables

| Variable | Default | Description |
|----------|---------|-------------|
| DB_PATH | kanban.db | Path to the SQLite database file |
| OPENROUTER_API_KEY | (empty) | Required for AI chat |
| SECRET_KEY | dev-secret-key-... | JWT signing key — change in production |
