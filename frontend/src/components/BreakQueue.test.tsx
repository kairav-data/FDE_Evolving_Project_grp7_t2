import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { BreakQueue } from "./BreakQueue";
import { mockFetchOnce, ticket } from "../test/fixtures";

describe("BreakQueue", () => {
  it("loads and lists breaks, and selects on click", async () => {
    mockFetchOnce({ total: 1, items: [ticket] });
    const onSelect = vi.fn();
    render(<BreakQueue onSelect={onSelect} />);
    const row = await screen.findByText("BRK00001");
    await userEvent.click(row);
    expect(onSelect).toHaveBeenCalledWith(ticket);
  });

  it("shows an error when the API fails", async () => {
    mockFetchOnce({ detail: "boom" }, 500);
    render(<BreakQueue onSelect={vi.fn()} />);
    expect(await screen.findByRole("alert")).toHaveTextContent("boom");
  });
});
