import { api, ApiError } from "./client";
import { mockFetchOnce } from "../test/fixtures";

describe("api client", () => {
  it("posts the question to /api/sop/ask", async () => {
    const spy = mockFetchOnce({ question: "q", answer: "a", citations: [], grounded: true });
    const res = await api.askSop("What is the cut-off?");
    expect(res.answer).toBe("a");
    const [url, init] = spy.mock.calls[0];
    expect(url).toBe("/api/sop/ask");
    expect(init?.method).toBe("POST");
    expect(JSON.parse(init?.body as string)).toEqual({ question: "What is the cut-off?" });
  });

  it("throws ApiError with backend detail on failure", async () => {
    mockFetchOnce({ detail: "run is not awaiting approval" }, 409);
    await expect(api.decide("t1", { decision: "approve", approver: "x" })).rejects.toEqual(
      new ApiError(409, "run is not awaiting approval"),
    );
  });
});
