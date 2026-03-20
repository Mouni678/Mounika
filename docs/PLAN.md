# High level steps for project

## Quality Bar (applies to every part)

Unit tests
- Frontend (Vitest): minimum `>= 80%` coverage for `lines` and `statements`, measured by `npm test:unit -- --coverage`.
- Backend (pytest): minimum `>= 80%` coverage for `lines` (and `branches` where practical), measured by the backend coverage command you add (must be documented in this file).
- New code must include unit tests for core logic (state transforms, parsing, data validation, and adapter functions).

Integration tests
- Frontend E2E (Playwright): cover the core Kanban user journeys with deterministic selectors (`data-testid` where helpful).
- Backend integration: cover each API route with a real FastAPI stack (using `TestClient` / async test client) and verify persistence behavior with a temp sqlite DB.
- When AI is involved: integration tests must use a mocked/stubbed AI response by default; include one opt-in smoke test for real OpenRouter connectivity (guarded by env vars).

Success criteria
- `npm test:unit` and `npm test:e2e` pass locally.
- Backend integration suite passes against a temporary sqlite database.
- No missing critical selectors for stable E2E assertions.

Part 1: Plan

Checklist (agent)
- [ ] Expand this document so every part includes: detailed substeps, what to test, and success criteria.
- [ ] Add a frontend implementation guide (`frontend/Agent.md`) describing the existing Kanban code and test structure.
- [ ] Add an explicit test strategy section for future auth/DB/AI/Chat additions (what is mocked vs real).
- [ ] Get explicit user approval for the plan before major scaffolding work starts.

Tests
- [ ] None required beyond reviewing documentation consistency.

Part 2: Scaffolding

Checklist (agent)
- [ ] Add/confirm Docker setup that runs the backend and serves static frontend output.
- [ ] Implement FastAPI backend skeleton in `backend/`.
- [ ] Add server start/stop scripts in `scripts/` (all target OSes requested by the repo).
- [ ] Confirm backend serves a minimal static “hello world” and exposes at least one example API endpoint.
- [ ] Document local dev commands for both frontend and backend.

Tests
- [ ] Frontend: Playwright smoke test that `GET /` returns the expected HTML content.
- [ ] Backend: integration test hitting the example API endpoint.

Success criteria
- [ ] Docker run locally serves the static frontend and backend endpoint correctly.

Part 3: Add in Frontend

Checklist (agent)
- [ ] Update frontend build so it can be statically built and served at `/` from the backend container (or equivalent approach decided during scaffolding).
- [ ] Ensure the existing Kanban demo renders at `/`.
- [ ] Ensure DnD/card CRUD remains functional after the build/serve integration.
- [ ] Add/adjust frontend unit tests to maintain `>= 80%` coverage.
- [ ] Add/adjust Playwright tests for: load, rename column, add card, delete card, move card.

Tests
- [ ] `npm test:unit -- --coverage` meets coverage threshold.
- [ ] `npm test:e2e` covers the Kanban demo flows.

Success criteria
- [ ] Kanban board is visible at `/` in Docker and the E2E suite passes.

Part 4: Add in a fake user sign in experience

Checklist (agent)
- [ ] Implement login/logout routes and session storage (dummy credentials: `user` / `password`).
- [ ] Ensure unauthenticated users are redirected to login.
- [ ] Ensure auth state gates Kanban access on `/`.
- [ ] Keep the UX minimal and consistent with the existing styling approach.
- [ ] Add unit + integration tests for auth flows.

Tests
- [ ] Frontend E2E: login then Kanban visible; logout then Kanban hidden.
- [ ] Backend integration tests: session is created/validated and Kanban endpoints require auth.

Success criteria
- [ ] Auth works end-to-end in Docker; E2E suite passes reliably.

Part 5: Database modeling

Checklist (agent)
- [ ] Propose a DB schema for: users, boards, columns, cards (and ordering).
- [ ] Save schema proposal as JSON in `docs/` (as requested) and get user sign-off.
- [ ] Document any migration/initialization strategy for sqlite (create DB if missing).

Tests
- [ ] Backend unit tests for schema adapter/validation (even if schema is represented as JSON).
- [ ] Backend integration tests that initialize a blank DB cleanly.

Success criteria
- [ ] Schema proposal approved by user.

Part 6: Backend

Checklist (agent)
- [ ] Add API routes to read and modify Kanban per user.
- [ ] Persist changes in sqlite with deterministic ordering.
- [ ] Create DB on demand if it doesn’t exist.
- [ ] Add validation (server-side) for payload shapes coming from the frontend and from AI updates.
- [ ] Write thorough backend unit tests for transforms and validation.
- [ ] Write backend integration tests that verify persistence (write then read).

Tests
- [ ] Backend unit coverage >= `80%` (document the exact coverage command).
- [ ] Backend integration suite covers each route.

Success criteria
- [ ] API behaves correctly across multiple sequential updates for the same user.

Part 7: Frontend + Backend

Checklist (agent)
- [ ] Wire frontend Kanban state to backend API (read on load; updates on rename/add/delete/move).
- [ ] Add optimistic updates only if you also test rollback/error handling.
- [ ] Ensure UI refresh occurs after successful backend updates.
- [ ] Update E2E tests so they verify persistence (reload retains changes).

Tests
- [ ] Frontend E2E persistence scenario: rename/add/move then refresh and assert state remains.
- [ ] Frontend unit tests continue meeting coverage threshold.

Success criteria
- [ ] Kanban is persistent across page reloads.

Part 8: AI connectivity

Checklist (agent)
- [ ] Implement backend AI call via OpenRouter.
- [ ] Add an AI connectivity smoke test using a simple prompt (example: “2+2”).
- [ ] Keep API keys server-side only; document required env vars.
- [ ] Default tests should mock AI to avoid flaky network dependencies.

Tests
- [ ] AI connectivity: opt-in integration smoke test guarded by env var presence.
- [ ] Default integration tests use mocked AI.

Success criteria
- [ ] Real AI call works when explicitly enabled; normal CI remains deterministic.

Part 9: Structured AI updates

Checklist (agent)
- [ ] Send the Kanban JSON + user question + conversation history to the AI.
- [ ] Enforce Structured Outputs and validate the response shape server-side.
- [ ] If AI includes a Kanban update, apply it transactionally to the user’s board state.
- [ ] Add a clear fallback if AI output is invalid (must be tested).

Tests
- [ ] Unit tests for parsing/validation of structured AI outputs.
- [ ] Integration tests for: AI response without update; AI response with update; invalid AI output.
- [ ] Coverage >= `80%` for newly added logic.

Success criteria
- [ ] AI can update the Kanban deterministically with validated input/output.

Part 10: AI chat sidebar + live UI refresh

Checklist (agent)
- [ ] Add sidebar widget for full AI chat.
- [ ] Maintain conversation history in the client (or server, based on the chosen approach).
- [ ] Apply AI-suggested Kanban updates to the UI (trigger refresh after backend persists).
- [ ] Add E2E tests covering chat flows with mocked AI responses.

Tests
- [ ] Frontend E2E: chat sends message, assistant responds, and board updates when AI includes an update.
- [ ] Backend integration tests for the chat endpoint and update application.

Success criteria
- [ ] Chat experience is smooth and UI always reflects the latest persisted board state.