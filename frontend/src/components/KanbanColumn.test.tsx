import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState } from "react";
import { DndContext } from "@dnd-kit/core";
import type { Card, Column } from "@/lib/kanban";
import { KanbanColumn } from "@/components/KanbanColumn";

const emptyHandlers = () => ({
  onRename: vi.fn(),
  onAddCard: vi.fn(),
  onDeleteCard: vi.fn(),
});

describe("KanbanColumn", () => {
  it("shows empty-state drop prompt when there are no cards", () => {
    const column: Column = { id: "col-empty", title: "Empty", cardIds: [] };
    const cards: Card[] = [];

    const { onRename, onAddCard, onDeleteCard } = emptyHandlers();

    render(
      <DndContext>
        <KanbanColumn
          column={column}
          cards={cards}
          onRename={onRename}
          onAddCard={onAddCard}
          onDeleteCard={onDeleteCard}
        />
      </DndContext>
    );

    expect(screen.getByText("0 cards")).toBeInTheDocument();
    expect(screen.getByText(/drop a card here/i)).toBeInTheDocument();
  });

  it("calls onRename when the column title changes", async () => {
    const user = userEvent.setup();

    const { onRename, onAddCard, onDeleteCard } = emptyHandlers();

    const columnBase: Column = { id: "col-a", title: "A", cardIds: [] };
    const Wrapper = () => {
      const [title, setTitle] = useState(columnBase.title);
      return (
        <DndContext>
          <KanbanColumn
            column={{ ...columnBase, title }}
            cards={[]}
            onRename={(columnId, nextTitle) => {
              setTitle(nextTitle);
              onRename(columnId, nextTitle);
            }}
            onAddCard={onAddCard}
            onDeleteCard={onDeleteCard}
          />
        </DndContext>
      );
    };

    render(
      <Wrapper />
    );

    const input = screen.getByLabelText(/column title/i);
    await user.clear(input);
    await user.type(input, "Renamed");

    expect(onRename).toHaveBeenLastCalledWith("col-a", "Renamed");
  });
});

