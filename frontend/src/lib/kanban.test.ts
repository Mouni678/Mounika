import { createId, moveCard, type Column } from "@/lib/kanban";

describe("moveCard", () => {
  const baseColumns: Column[] = [
    { id: "col-a", title: "A", cardIds: ["card-1", "card-2"] },
    { id: "col-b", title: "B", cardIds: ["card-3"] },
  ];

  it("reorders cards in the same column", () => {
    const result = moveCard(baseColumns, "card-2", "card-1");
    expect(result[0].cardIds).toEqual(["card-2", "card-1"]);
  });

  it("moves cards to another column", () => {
    const result = moveCard(baseColumns, "card-2", "card-3");
    expect(result[0].cardIds).toEqual(["card-1"]);
    expect(result[1].cardIds).toEqual(["card-2", "card-3"]);
  });

  it("drops cards to the end of a column", () => {
    const result = moveCard(baseColumns, "card-1", "col-b");
    expect(result[0].cardIds).toEqual(["card-2"]);
    expect(result[1].cardIds).toEqual(["card-3", "card-1"]);
  });

  it("no-ops when reordering within same column to the same index", () => {
    const result = moveCard(baseColumns, "card-1", "card-1");
    expect(result).toEqual(baseColumns);
  });

  it("no-ops when active card id is unknown", () => {
    const result = moveCard(baseColumns, "unknown-card", "card-3");
    expect(result).toEqual(baseColumns);
  });

  it("no-ops when over id is unknown", () => {
    const result = moveCard(baseColumns, "card-2", "unknown-id");
    expect(result).toEqual(baseColumns);
  });

  it("moves a card to the end when dragging over its column drop zone", () => {
    // active card and over column are the same column, so we hit the
    // `activeColumnId === overColumnId && isOverColumn` branch.
    const result = moveCard(baseColumns, "card-3", "col-b");
    expect(result[1].cardIds).toEqual(["card-3"]);
  });

  it("inserts a card at the correct position when the target column has multiple cards", () => {
    const columns: Column[] = [
      { id: "col-a", title: "A", cardIds: ["card-1"] },
      { id: "col-b", title: "B", cardIds: ["card-2", "card-3"] },
    ];

    // dropping onto the first card inserts before it
    const resultFirst = moveCard(columns, "card-1", "card-2");
    expect(resultFirst[0].cardIds).toEqual([]);
    expect(resultFirst[1].cardIds).toEqual(["card-1", "card-2", "card-3"]);

    // dropping onto the second card inserts before it (between card-2 and card-3)
    const resultSecond = moveCard(columns, "card-1", "card-3");
    expect(resultSecond[0].cardIds).toEqual([]);
    expect(resultSecond[1].cardIds).toEqual(["card-2", "card-1", "card-3"]);
  });
});

describe("createId", () => {
  it("creates an id with the given prefix in UUID format", () => {
    const id = createId("card");
    expect(id).toMatch(
      /^card-[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/
    );
  });
});
