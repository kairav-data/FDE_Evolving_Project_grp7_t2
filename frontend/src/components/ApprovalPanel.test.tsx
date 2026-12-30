import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ApprovalPanel } from "./ApprovalPanel";
import { approvalRequest } from "../test/fixtures";

describe("ApprovalPanel (four-eyes)", () => {
  it("disables decisions until an approver is entered", async () => {
    render(<ApprovalPanel request={approvalRequest} onDecide={vi.fn()} />);
    expect(screen.getByRole("button", { name: "Approve" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "Reject" })).toBeDisabled();
    await userEvent.type(screen.getByLabelText("approver"), "analyst2");
    expect(screen.getByRole("button", { name: "Approve" })).toBeEnabled();
  });

  it("sends approve when the draft is unchanged", async () => {
    const onDecide = vi.fn();
    render(<ApprovalPanel request={approvalRequest} onDecide={onDecide} />);
    await userEvent.type(screen.getByLabelText("approver"), "analyst2");
    await userEvent.click(screen.getByRole("button", { name: "Approve" }));
    expect(onDecide).toHaveBeenCalledWith({ decision: "approve", approver: "analyst2", comment: "" });
  });

  it("sends edit with the new message when the draft is changed", async () => {
    const onDecide = vi.fn();
    render(<ApprovalPanel request={approvalRequest} onDecide={onDecide} />);
    const box = screen.getByLabelText("draft message");
    await userEvent.clear(box);
    await userEvent.type(box, "New text");
    await userEvent.type(screen.getByLabelText("approver"), "analyst2");
    await userEvent.click(screen.getByRole("button", { name: "Approve with edits" }));
    expect(onDecide).toHaveBeenCalledWith(
      expect.objectContaining({ decision: "edit", edited_message: "New text" }),
    );
  });

  it("sends reject with a comment", async () => {
    const onDecide = vi.fn();
    render(<ApprovalPanel request={approvalRequest} onDecide={onDecide} />);
    await userEvent.type(screen.getByLabelText("approver"), "analyst2");
    await userEvent.type(screen.getByLabelText("comment"), "wrong counterparty");
    await userEvent.click(screen.getByRole("button", { name: "Reject" }));
    expect(onDecide).toHaveBeenCalledWith({
      decision: "reject",
      approver: "analyst2",
      comment: "wrong counterparty",
    });
  });

  it("shows the SOP citations backing the proposal", () => {
    render(<ApprovalPanel request={approvalRequest} onDecide={vi.fn()} />);
    expect(screen.getByText(/SOP-003 §3. Steps/)).toBeInTheDocument();
  });
});
