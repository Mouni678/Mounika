import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { NewCardForm } from "@/components/NewCardForm";

describe("NewCardForm", () => {
  it("submits a new card with trimmed title/details", async () => {
    const onAdd = vi.fn();
    const user = userEvent.setup();

    render(<NewCardForm onAdd={onAdd} />);

    await user.click(screen.getByRole("button", { name: /add a card/i }));

    await user.type(
      screen.getByPlaceholderText(/card title/i),
      "  New card  "
    );
    await user.type(screen.getByPlaceholderText(/details/i), "  Notes  ");

    await user.click(screen.getByRole("button", { name: /add card/i }));

    expect(onAdd).toHaveBeenCalledTimes(1);
    expect(onAdd).toHaveBeenCalledWith("New card", "Notes");
    // Form closes after submit
    expect(screen.queryByPlaceholderText(/card title/i)).not.toBeInTheDocument();
  });

  it("does not submit when title is empty", async () => {
    const onAdd = vi.fn();
    const user = userEvent.setup();

    render(<NewCardForm onAdd={onAdd} />);

    await user.click(screen.getByRole("button", { name: /add a card/i }));
    await user.type(screen.getByPlaceholderText(/details/i), "Some details");

    await user.click(screen.getByRole("button", { name: /add card/i }));

    expect(onAdd).not.toHaveBeenCalled();
  });

  it("cancels and resets the form", async () => {
    const onAdd = vi.fn();
    const user = userEvent.setup();

    render(<NewCardForm onAdd={onAdd} />);

    await user.click(screen.getByRole("button", { name: /add a card/i }));
    await user.type(screen.getByPlaceholderText(/card title/i), "Temp");

    await user.click(screen.getByRole("button", { name: /cancel/i }));

    expect(onAdd).not.toHaveBeenCalled();
    // Inputs are unmounted
    expect(screen.queryByPlaceholderText(/card title/i)).not.toBeInTheDocument();
  });
});

