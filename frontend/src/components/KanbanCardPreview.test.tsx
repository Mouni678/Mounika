import { render, screen } from "@testing-library/react";
import { KanbanCardPreview } from "@/components/KanbanCardPreview";
import type { Card } from "@/lib/kanban";

describe("KanbanCardPreview", () => {
  it("renders card title and details", () => {
    const card: Card = {
      id: "card-1",
      title: "Preview title",
      details: "Preview details",
    };

    render(<KanbanCardPreview card={card} />);

    expect(screen.getByText("Preview title")).toBeInTheDocument();
    expect(screen.getByText("Preview details")).toBeInTheDocument();
  });
});

