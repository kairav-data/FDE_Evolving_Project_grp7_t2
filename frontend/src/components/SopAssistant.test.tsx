import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { SopAssistant } from "./SopAssistant";
import { approvalRequest, mockFetchOnce } from "../test/fixtures";

describe("SopAssistant", () => {
  it("shows a cited answer", async () => {
    mockFetchOnce({
      question: "cut-off?",
      answer: "18:00 IST [SOP-010 §1. Interface]",
      citations: approvalRequest.citations,
      grounded: true,
    });
    render(<SopAssistant />);
    await userEvent.type(screen.getByLabelText("question"), "What is the cut-off?");
    await userEvent.click(screen.getByRole("button", { name: "Ask" }));
    expect(await screen.findByTestId("answer")).toHaveTextContent("18:00 IST");
    expect(screen.getByLabelText("citations")).toBeInTheDocument();
  });

  it("flags ungrounded answers", async () => {
    mockFetchOnce({ question: "x", answer: "I could not find this", citations: [], grounded: false });
    render(<SopAssistant />);
    await userEvent.type(screen.getByLabelText("question"), "weather today?");
    await userEvent.click(screen.getByRole("button", { name: "Ask" }));
    expect(await screen.findByText("Not found in SOPs.")).toBeInTheDocument();
  });
});
