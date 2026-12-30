from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from sdc.api.container import Container, get_container
from sdc.domain.models import ApprovalDecision

router = APIRouter(prefix="/agent/runs", tags=["agent"])


class StartRun(BaseModel):
    break_id: str
    email_body: str | None = None


@router.post("")
def start_run(body: StartRun, c: Container = Depends(get_container)) -> dict:
    if not c.repo.get_break(body.break_id):
        raise HTTPException(404, f"break {body.break_id} not found")
    return c.runner.start(body.break_id, body.email_body)


@router.get("/{thread_id}")
def get_run(thread_id: str, c: Container = Depends(get_container)) -> dict:
    snap = c.runner.snapshot(thread_id)
    if not snap["state"]:
        raise HTTPException(404, f"run {thread_id} not found")
    return snap


@router.post("/{thread_id}/decision")
def decide(
    thread_id: str, decision: ApprovalDecision, c: Container = Depends(get_container)
) -> dict:
    snap = c.runner.snapshot(thread_id)
    if not snap["pending_approval"]:
        raise HTTPException(409, "run is not awaiting approval")
    return c.runner.resume(thread_id, decision.model_dump())


@router.get("/-/outbox")
def outbox(c: Container = Depends(get_container)) -> list[dict]:
    """Approved items waiting to be sent / written to the EOD batch."""
    return c.deps.outbox
