def test_health(client):
    assert client.get("/api/health").json()["status"] == "ok"


def test_list_and_get_break(client):
    page = client.get("/api/breaks?limit=5").json()
    assert page["total"] == 300 and len(page["items"]) == 5
    bid = page["items"][0]["break_id"]
    assert client.get(f"/api/breaks/{bid}").json()["break_id"] == bid
    assert client.get("/api/breaks/NOPE").status_code == 404


def test_triage_endpoint(client):
    bid = client.get("/api/breaks?limit=1").json()["items"][0]["break_id"]
    body = client.post(f"/api/breaks/{bid}/triage").json()
    assert {"break_type", "severity", "confidence", "next_step"} <= body.keys()


def test_sop_ask_has_citations(client):
    body = client.post("/api/sop/ask", json={"question": "What is the Settlement Core cut-off?"})
    data = body.json()
    assert data["grounded"] and data["citations"]


def test_agent_run_and_decision(client):
    breaks = client.get("/api/breaks?limit=300").json()["items"]
    bid = next(b["break_id"] for b in breaks if b["break_type"] == "PRICE_QTY_MISMATCH")
    run = client.post("/api/agent/runs", json={"break_id": bid, "email_body": ""}).json()
    assert run["pending_approval"]
    done = client.post(
        f"/api/agent/runs/{run['thread_id']}/decision",
        json={"decision": "approve", "approver": "analyst2"},
    ).json()
    assert done["state"]["status"] == "DONE"
    again = client.post(
        f"/api/agent/runs/{run['thread_id']}/decision",
        json={"decision": "approve", "approver": "analyst2"},
    )
    assert again.status_code == 409
