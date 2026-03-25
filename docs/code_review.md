# Code Review: Kanban Studio

## Project Summary

Kanban Studio is a project management MVP featuring a single-board Kanban UI with drag-and-drop functionality, AI chat integration via OpenRouter, and a FastAPI backend with SQLite persistence. The application is containerized with Docker.

## Architecture Overview

- **Frontend**: Next.js 16.1.6 with React 19, TypeScript, Tailwind CSS, @dnd-kit for drag-and-drop
- **Backend**: FastAPI (Python 3.12) with SQLite, JWT authentication, OpenRouter AI integration
- **Infrastructure**: Multi-stage Docker build, platform-specific start/stop scripts

---

## Frontend Code Review

### Strengths

1. **Clean Component Architecture**: Well-separated components (`KanbanBoard`, `KanbanColumn`, `KanbanCard`, `NewCardForm`) with clear responsibility boundaries.

2. **Type Safety**: Strong TypeScript types defined in `src/lib/kanban.ts` for `Card`, `Column`, and `BoardData`.

3. **Pure Functions**: The `moveCard` function in `kanban.ts:84-162` is a well-designed pure function for handling card movements.

4. **Test Coverage**: Unit tests for all major components and Playwright E2E tests covering core user flows.

### Issues & Recommendations

#### 1. Missing Backend Integration (Critical)

**Location**: `frontend/src/components/KanbanBoard.tsx:19`

```typescript
const [board, setBoard] = useState<BoardData>(() => initialData);
```

The frontend is entirely client-side with no API integration. State is lost on page refresh.

**Recommendation**: Implement API calls to sync with the backend (`/api/board`, `/api/cards`, etc.) using React Query or SWR for data fetching and cache management.

---

#### 2. No Error Handling in Drag Operations

**Location**: `frontend/src/components/KanbanBoard.tsx:32-44`

```typescript
const handleDragEnd = useCallback((event: DragEndEvent) => {
  // No error handling if moveCard fails or API call fails
  setBoard((prev) => ({
    ...prev,
    columns: moveCard(prev.columns, active.id as string, over.id as string),
  }));
}, []);
```

**Recommendation**: Add optimistic updates with rollback capability and user-facing error notifications when API calls fail.

---

#### 3. Unused Dependency: `@dnd-kit/sortable`

**Location**: `frontend/package.json:18`

```json
"@dnd-kit/sortable": "^10.0.0"
```

This package is imported but never used in the codebase. The sorting is implemented manually in `moveCard`.

**Recommendation**: Either use the package's `useSortable` hook or remove it to reduce bundle size.

---

#### 4. Hardcoded Initial Data

**Location**: `frontend/src/lib/kanban.ts:18-72`

The `initialData` contains hardcoded card IDs and content that don't match what the backend would generate.

**Recommendation**: Define a separate `DEFAULT_BOARD_TEMPLATE` for initial board creation, distinct from runtime data.

---

#### 5. Missing Data Test IDs

Some components may lack consistent `data-testid` attributes for reliable E2E testing. The existing tests use both `data-testid` and role-based selectors inconsistently.

**Recommendation**: Standardize on `data-testid` attributes for all interactive elements to ensure stable E2E selectors.

---

## Backend Code Review

### Strengths

1. **Clean API Design**: RESTful endpoints with proper HTTP methods and status codes.

2. **SQL Injection Protection**: All queries use parameterized statements.

3. **Test Fixtures**: Well-structured test setup with isolated temp databases per test.

4. **Tool-Based AI Integration**: The chat service uses OpenAI's tool-calling pattern effectively.

### Issues & Recommendations

#### 1. Hardcoded Credentials (Security)

**Location**: `backend/app/config.py:15-16`

```python
VALID_USERNAME = "user"
VALID_PASSWORD = "password"
```

**Recommendation**: Even for MVP, store credentials in environment variables at minimum. Consider adding a note about password hashing for production readiness.

---

#### 2. JWT Secret Key Default (Security)

**Location**: `backend/app/config.py:4`

```python
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-in-production")
```

**Recommendation**: Require the `SECRET_KEY` environment variable to be set explicitly, failing fast if missing in production.

---

#### 3. No Password Hashing

**Location**: `backend/app/auth.py:38-42`

```python
if form.username != config.VALID_USERNAME or form.password != config.VALID_PASSWORD:
    raise HTTPException(...)
```

Passwords are compared in plain text. While this is acceptable for hardcoded MVP credentials, the schema stores passwords in plain text.

**Recommendation**: Use `bcrypt` or `passlib` for password hashing, even for the MVP, to establish good patterns.

---

#### 4. Database Connection Management

**Location**: `backend/app/database.py:15-20`

```python
def get_db() -> Generator[sqlite3.Connection, None, None]:
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()
```

Each request creates a new connection. This is fine for SQLite but doesn't scale.

**Recommendation**: Consider connection pooling if the application grows, though SQLite limits apply.

---

#### 5. AI Tool Case Sensitivity

**Location**: `backend/app/services/chat.py:79`

```python
"SELECT id FROM columns WHERE board_id = ? AND LOWER(title) = LOWER(?)",
```

Card and column lookups are case-insensitive via `LOWER()`, but this behavior isn't documented or tested.

**Recommendation**: Add explicit tests for case variations and document the matching behavior.

---

#### 6. No Input Validation on Chat Message Length

**Location**: `backend/app/routers/chat.py:16-29`

The chat endpoint accepts arbitrarily long messages and history arrays.

**Recommendation**: Add Pydantic validators for message length and history array size limits.

---

#### 7. Missing CORS Configuration for Production

**Location**: `backend/app/main.py:23-29`

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    ...
)
```

CORS is hardcoded to localhost origins.

**Recommendation**: Use environment variables for `ALLOWED_ORIGINS` with sensible defaults.

---

#### 8. Static File Mounting Order

**Location**: `backend/app/main.py:36-37`

```python
if config.STATIC_DIR.exists():
    app.mount("/", StaticFiles(...), html=True), name="static")
```

The static mount is at the root `/` which could potentially shadow API routes if not careful with router prefix ordering.

**Recommendation**: Verify API routes take precedence or consider mounting static files under a different path.

---

## Infrastructure Review

### Dockerfile

#### 1. Incomplete Backend Dependencies

**Location**: `Dockerfile:16-21`

The Dockerfile manually installs dependencies instead of using `uv sync`:

```dockerfile
RUN uv pip install --system \
    "fastapi>=0.115.0" \
    ...
```

**Recommendation**: Use `uv sync --frozen` with the lock file for reproducible builds:

```dockerfile
COPY backend/uv.lock ./
RUN uv sync --frozen --no-dev --system
```

---

#### 2. No .dockerignore

**Location**: `pm/.dockerignore` exists but may not exclude all necessary files.

**Recommendation**: Ensure `.dockerignore` excludes `node_modules`, `.next`, `coverage`, `test-results`, `__pycache__`, `.pytest_cache`, and `.git`.

---

### Scripts

#### 1. No Error Handling in Scripts

**Location**: `scripts/start.sh`

```bash
docker build -t kanban-studio .
docker run -d ...
```

**Recommendation**: Add error checking and cleanup logic if Docker build or run fails.

---

## Testing Review

### Frontend Tests

#### 1. Incomplete Test Coverage

The unit tests in `KanbanBoard.test.tsx` cover basic rendering, renaming, and card CRUD. Missing coverage:

- Drag and drop between columns
- Error states
- Edge cases (empty columns, duplicate names)

**Recommendation**: Add tests for drag-and-drop behavior using `@testing-library/user-event` or mock `@dnd-kit`.

---

#### 2. E2E Test Flakiness Risk

**Location**: `frontend/tests/kanban.spec.ts:19-25`

```typescript
await card.dragTo(targetColumn);
```

Drag-and-drop E2E tests can be flaky depending on timing.

**Recommendation**: Add retry logic or explicit waits for drag operations.

---

### Backend Tests

#### 1. Missing Integration Tests for AI

**Location**: `backend/tests/test_chat.py`

While the chat endpoint exists, tests likely mock AI responses. There's no way to verify real AI connectivity without env vars.

**Recommendation**: Add an opt-in integration test guarded by `OPENROUTER_API_KEY` presence.

---

#### 2. No Test for Card Position Ordering

The `move_card` endpoint updates positions, but there are no tests verifying position integrity after multiple moves.

**Recommendation**: Add tests that move cards multiple times and verify ordering.

---

## Code Quality Observations

### Positive Patterns

1. **Consistent naming conventions** across frontend and backend
2. **Proper separation of concerns** in both layers
3. **Use of typed responses** (Pydantic models, TypeScript interfaces)
4. **Parameterized SQL queries** preventing injection attacks

### Areas for Improvement

1. **No linting configuration for Python** (no `ruff`, `flake8`, or `black` configured)
2. **No CI/CD pipeline** defined in repository
3. **No environment variable documentation** beyond code comments
4. **Missing API documentation** (no OpenAPI/Swagger UI configuration visible)

---

## Security Considerations

1. **JWT Token Expiry**: 8 hours is long for an MVP; consider shorter duration with refresh tokens.

2. **No Rate Limiting**: API endpoints have no rate limiting, vulnerable to abuse.

3. **No HTTPS Enforcement**: Scripts don't configure HTTPS, acceptable for local dev but needs attention.

4. **AI API Key Exposure Risk**: The key is passed as env var, which is correct, but ensure it's never logged.

---

## Performance Considerations

1. **Frontend Bundle Size**: `@dnd-kit` packages add ~30KB gzipped. Consider tree-shaking.

2. **Backend Database**: SQLite is suitable for MVP but won't scale for concurrent users.

3. **No Caching**: Board state is fetched on every page load; consider client-side caching.

---

## Summary & Priority Recommendations

### Critical (Must Fix)

1. Integrate frontend with backend API
2. Add password hashing (even for MVP)
3. Require `SECRET_KEY` env var in production

### Important (Should Fix)

4. Add error handling for API calls in frontend
5. Fix Dockerfile to use `uv sync`
6. Add input validation for chat messages
7. Document environment variables

### Nice to Have

8. Add Python linting (ruff)
9. Add CI/CD pipeline
10. Add rate limiting
11. Remove unused `@dnd-kit/sortable` dependency

---

## Files Reviewed

### Frontend
- `src/app/page.tsx`
- `src/components/KanbanBoard.tsx`
- `src/components/KanbanBoard.test.tsx`
- `src/lib/kanban.ts`
- `src/app/globals.css`
- `package.json`
- `playwright.config.ts`
- `tests/kanban.spec.ts`

### Backend
- `app/main.py`
- `app/config.py`
- `app/database.py`
- `app/models.py`
- `app/auth.py`
- `app/routers/board.py`
- `app/routers/cards.py`
- `app/routers/chat.py`
- `app/services/chat.py`
- `pyproject.toml`
- `tests/conftest.py`

### Infrastructure
- `Dockerfile`
- `scripts/start.sh`
- `docs/PLAN.md`
- `CLAUDE.md`
- `AGENTS.md`

---

*Review conducted on March 20, 2026*
