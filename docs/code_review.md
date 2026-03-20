# Code Review: Kanban Studio

**Date:** 2026-03-20
**Branch:** update-pm
**Scope:** Full repository review — frontend source, tests, config, and project structure

---

## Summary

The frontend is well-structured, readable, and follows the project's stated conventions. The component hierarchy is clear, data flow is unidirectional, and test coverage is solid. All code-level issues have been resolved. The remaining items are structural/project-level tasks that require a decision or additional context before acting.

---

## Resolved Issues

### Bug: Potential `undefined` card crash (`KanbanBoard.tsx`)

`board.cards[cardId]` can return `undefined` if a cardId exists in `column.cardIds` but is absent from `board.cards`. The result is now filtered with a type predicate before being passed to `KanbanColumn`:

```tsx
cards={column.cardIds
  .map((cardId) => board.cards[cardId])
  .filter((card): card is Card => card !== undefined)}
```

---

### Bug: Delete button triggering drag (`KanbanCard.tsx`)

The drag `{...listeners}` are spread on the parent `<article>`. Clicking "Remove" would also fire the `pointerdown` drag listener. Fixed by adding `onPointerDown={(e) => e.stopPropagation()}` to the delete button.

---

### Quality: Pointless `useMemo` (`KanbanBoard.tsx`)

`useMemo(() => board.cards, [board.cards])` performed no computation — it returned the same reference unchanged. Removed; `board.cards` is now used directly.

---

### Quality: No `useCallback` on event handlers (`KanbanBoard.tsx`)

All five event handlers (`handleDragStart`, `handleDragEnd`, `handleRenameColumn`, `handleAddCard`, `handleDeleteCard`) were recreated on every render, causing all columns to re-render unnecessarily. All are now wrapped in `useCallback`.

---

### Quality: Duplicated card markup (`KanbanCard.tsx`, `KanbanCardPreview.tsx`)

Both components shared identical HTML and Tailwind for the card title/details block. Extracted into a new `CardBody.tsx` component. `KanbanCard` passes the delete button as `children`; `KanbanCardPreview` renders `CardBody` alone.

---

### Quality: Weak ID generation (`kanban.ts`)

`createId` used `Math.random().toString(36).slice(2, 8)` — only ~31 bits of randomness, with a small collision window. Replaced with `crypto.randomUUID()`, which is available in all modern browsers and Node 19+.

---

### Accessibility: Generic column title label (`KanbanColumn.tsx`)

All five column inputs shared `aria-label="Column title"`, making them indistinguishable to screen readers. Changed to `aria-label={\`Column title: ${column.title}\`}`.

---

### Accessibility: Unlabelled columns section (`KanbanBoard.tsx`)

The `<section>` wrapping all columns had no accessible name. Added `aria-label="Kanban columns"`.

---

### Test: Fragile E2E drag test (`tests/kanban.spec.ts`)

The drag test used raw `page.mouse.move/down/up` with a hard-coded 120px y-offset, sensitive to layout changes. Replaced with `card.dragTo(targetColumn)` using Playwright's built-in drag API.

---

### Test: Ambiguous cross-column insert test (`kanban.test.ts`)

The existing test moved a card into a column with only one existing card, making insert-before and append indistinguishable. Added a dedicated test with two cards in the target column verifying both insertion positions (before first card, and between first and second card).

---

### Test: Loose `createId` regex (`kanban.test.ts`)

The regex `/^card-[a-z0-9]{6}[a-z0-9]+$/i` would pass almost any alphanumeric suffix. Updated to match the UUID format exactly:

```
/^card-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/
```

---

### Config: Empty `next.config.ts`

Added `output: "standalone"` in preparation for the planned Docker packaging step, which requires Next.js to emit a self-contained server bundle.

---

## Open Items

These items require a decision or additional context before they can be actioned.

### Nested git repositories

The outer repo at `pm/` contains a subdirectory `pm/pm/` that is itself a git repository. The actual project files live in the inner repo. This complicates tooling (git hooks, CI, IDE root detection).

**Recommended action:** Decide which is the canonical root. If `pm/pm/` is the real project, move its contents up one level so the repo root matches the project root.

---

### Placeholder `backend/AGENTS.md` and `scripts/AGENTS.md`

Both files contain only a single placeholder sentence. They provide no guidance to contributors or agents.

**Recommended action:** Fill in `backend/AGENTS.md` with the FastAPI architecture, API endpoints, DB schema, and auth approach once backend work begins. Update `scripts/AGENTS.md` with the expected script names and target platforms (Mac, PC, Linux).

---

### Missing `docs/PLAN.md`

`AGENTS.md` states: "Please review the docs/PLAN.md document before proceeding." The file does not exist.

**Recommended action:** Create `docs/PLAN.md` with the current implementation plan, or remove the reference from `AGENTS.md` if planning is tracked elsewhere.

---

## Missing Features (from `AGENTS.md` requirements)

Expected gaps for the current MVP stage, listed for tracking.

| Feature | Status |
|---|---|
| User sign-in (hardcoded credentials) | Not started |
| Backend FastAPI server | Not started |
| SQLite persistence | Not started |
| AI chat sidebar | Not started |
| Card editing (in addition to delete) | Not started |
| Docker packaging | Not started |
| Start/stop scripts (Mac, PC, Linux) | Not started |
| OpenRouter integration | Not started |
