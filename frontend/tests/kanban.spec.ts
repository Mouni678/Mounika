import { expect, test } from "@playwright/test";

test("loads the kanban board", async ({ page }) => {
  await page.goto("/");
  await expect(page.getByRole("heading", { name: "Kanban Studio" })).toBeVisible();
  await expect(page.locator('[data-testid^="column-"]')).toHaveCount(5);
});

test("adds a card to a column", async ({ page }) => {
  await page.goto("/");
  const firstColumn = page.locator('[data-testid^="column-"]').first();
  await firstColumn.getByRole("button", { name: /add a card/i }).click();
  await firstColumn.getByPlaceholder("Card title").fill("Playwright card");
  await firstColumn.getByPlaceholder("Details").fill("Added via e2e.");
  await firstColumn.getByRole("button", { name: /add card/i }).click();
  await expect(firstColumn.getByText("Playwright card")).toBeVisible();
});

test("moves a card between columns", async ({ page }) => {
  await page.goto("/");
  const card = page.getByTestId("card-card-1");
  const targetColumn = page.getByTestId("column-col-review");
  await card.dragTo(targetColumn);
  await expect(targetColumn.getByTestId("card-card-1")).toBeVisible();
});

test("renames a column", async ({ page }) => {
  await page.goto("/");

  const firstColumn = page.locator('[data-testid^="column-"]').first();
  const titleInput = firstColumn.getByLabel("Column title");

  await titleInput.fill("Renamed column");
  await expect(titleInput).toHaveValue("Renamed column");
});

test("deletes a card after adding it", async ({ page }) => {
  await page.goto("/");

  const firstColumn = page.locator('[data-testid^="column-"]').first();
  const addButton = firstColumn.getByRole("button", { name: /add a card/i });

  await addButton.click();
  await firstColumn.getByPlaceholder("Card title").fill("Playwright delete");
  await firstColumn.getByPlaceholder("Details").fill("To be removed");
  await firstColumn.getByRole("button", { name: /add card/i }).click();

  // KanbanCard uses `aria-label="Delete <title>"`.
  await page.locator('button[aria-label="Delete Playwright delete"]').click();

  await expect(page.getByText("Playwright delete")).toHaveCount(0);
});
