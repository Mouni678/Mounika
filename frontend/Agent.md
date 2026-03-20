# Frontend Agent (Kanban Studio)

## Current goal
Implement and maintain the MVP Kanban UI in Next.js, including card/column CRUD and drag-and-drop behavior, with unit + E2E coverage to a `>=80%` minimum threshold.

## How the app is wired today
- `src/app/page.tsx`
  - Renders `<KanbanBoard />` for the `/` route.
- `src/components/KanbanBoard.tsx`
  - Owns the in-memory `board` state (`BoardData`) via `useState`.
  - Handles rename, add card, delete card, and drag-and-drop moves.
  - Uses `@dnd-kit/core` (`DndContext`, `DragOverlay`) and `@dnd-kit/sortable` via child components.
- `src/components/KanbanColumn.tsx`
  - Renders the column title input, sortable cards list, empty-drop prompt, and the `<NewCardForm />`.
  - Uses `useDroppable` for drag-over highlighting and `SortableContext` for card ordering.
- `src/components/KanbanCard.tsx`
  - Renders a card plus a “Remove” button (`aria-label="Delete <title>"`).
  - Uses `useSortable` to support dragging.
- `src/components/NewCardForm.tsx`
  - Toggles a simple form (open/submit/cancel).
  - Calls `onAdd(title, details)` only when title is non-empty after trimming.
- `src/components/KanbanCardPreview.tsx`
  - Lightweight rendering used inside the drag overlay.

## Data model / pure logic
- `src/lib/kanban.ts`
  - `initialData` (columns + cards seed)
  - `moveCard(columns, activeId, overId)` (pure transform for drag)
  - `createId(prefix)` (ID generator)

## Tests and coverage expectations

### Unit tests (Vitest + Testing Library)
- Config: `vitest.config.ts`
  - `environment: "jsdom"`
  - `coverage` is restricted to `src/**` and enforces thresholds:
    - `lines >= 80`
    - `statements >= 80`
    - `functions >= 80`
    - `branches >= 75`
- Test files
  - `src/lib/kanban.test.ts`
    - Covers `moveCard` edge cases and `createId`.
  - `src/components/*`
    - `KanbanBoard.test.tsx`: rename/add/delete flows at the board level
    - `KanbanColumn.test.tsx`: empty state + rename callback path
    - `KanbanCard.test.tsx`: delete button calls handler
    - `KanbanCardPreview.test.tsx`: preview rendering
    - `NewCardForm.test.tsx`: submit/cancel/empty-title behavior

Run unit tests:
```bash
npm run test:unit -- --coverage
```

### Integration tests (Playwright E2E)
- Config: `playwright.config.ts`
  - Runs Next dev server at `http://127.0.0.1:3000`
  - Default project: Chromium
- E2E specs: `tests/kanban.spec.ts`
  - Load Kanban board (assert heading + 5 columns)
  - Add card to a column
  - Move card between columns
  - Rename a column
  - Delete a newly added card

Run E2E tests:
```bash
npm run test:e2e
```

## Selector guidance (keep E2E stable)
- Columns: `data-testid="column-<columnId>"`
- Cards: `data-testid="card-<cardId>"`
- Card delete button:
  - `aria-label="Delete <card title>"`
  - visible text: `Remove`
- Column title input:
  - `aria-label="Column title"`

## Extension guidance for future parts (auth, persistence, AI)
When Parts 4–7 add login and backend persistence:
- Keep unit tests focused on React/UI logic and pure transforms.
- Add E2E scenarios that verify persistence after refresh (rename/add/move/delete).

When Parts 9–10 add AI structured updates + chat:
- Mock AI responses by default for deterministic E2E.
- Add unit tests for response validation/parsing logic (backend) and for applying validated updates (frontend if applicable).

