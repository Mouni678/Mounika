import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import type { Card as CardType } from "@/lib/kanban";
import { KanbanCard } from "@/components/KanbanCard";

describe("KanbanCard", () => {
  it("calls onDelete when remove is clicked", async () => {
    const user = userEvent.setup();
    const onDelete = vi.fn();

    const card: CardType = {
      id: "card-1",
      title: "Deletable card",
      details: "Some details",
    };

    render(<KanbanCard card={card} onDelete={onDelete} />);

    const removeButton = screen.getByRole("button", {
      name: `Delete ${card.title}`,
    });

    await user.click(removeButton);
    expect(onDelete).toHaveBeenCalledTimes(1);
    expect(onDelete).toHaveBeenCalledWith(card.id);
  });
});

