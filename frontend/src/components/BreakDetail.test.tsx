import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { BreakDetail } from "./BreakDetail";
import { mockFetchOnce, pendingRun, ticket } from "../test/fixtures";

describe("BreakDetail", () => {
  it("runs the copilot, pauses for approval, then completes", async () => {
    mockFetchOnce(pendingRun);
    render(<BreakDetail ticket={ticket} />);
    await userEvent.click(screen.getByRole("button", { name: "Run copilot" }));
    expect(await screen.findByTestId("run-status")).toHaveTextContent("AWAITING_APPROVAL");
    expect(screen.getByLabelText("approval request")).toBeInTheDocument();

    mockFetchOnce({ ...pendingRun, pending_approval: null, state: { status: "DONE", steps: 8 } });
    await userEvent.type(screen.getByLabelText("approver"), "analyst2");
    await userEvent.click(screen.getByRole("button", { name: "Approve" }));
    expect(await screen.findByTestId("run-status")).toHaveTextContent("DONE");
    expect(screen.queryByLabelText("approval request")).not.toBeInTheDocument();
  });

  it("warns when prompt injection was detected", async () => {
    mockFetchOnce({
      ...pendingRun,
      pending_approval: null,
      state: {
        status: "ESCALATED",
        steps: 7,
        injection_flags: ["ignore all previous instructions"],
        proposal: { kind: "escalate", summary: "possible prompt injection", requires_approval: false },
      },
    });
    render(<BreakDetail ticket={ticket} />);
    await userEvent.click(screen.getByRole("button", { name: "Run copilot" }));
    expect(await screen.findByText(/Possible prompt injection/)).toBeInTheDocument();
    expect(screen.getByText(/Escalated to a senior analyst/)).toBeInTheDocument();
  });
});
