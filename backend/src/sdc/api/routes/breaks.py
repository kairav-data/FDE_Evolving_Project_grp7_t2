from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel

from sdc.api.container import Container, get_container
from sdc.domain.models import BreakTicket, TriageResult
from sdc.services.triage import TriageError, triage

router = APIRouter(prefix="/breaks", tags=["breaks"])


class BreakPage(BaseModel):
    total: int
    items: list[BreakTicket]


@router.get("", response_model=BreakPage)
def list_breaks(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    c: Container = Depends(get_container),
) -> BreakPage:
    return BreakPage(total=c.repo.count_breaks(), items=c.repo.list_breaks(limit, offset))


@router.get("/{break_id}", response_model=BreakTicket)
def get_break(break_id: str, c: Container = Depends(get_container)) -> BreakTicket:
    ticket = c.repo.get_break(break_id)
    if not ticket:
        raise HTTPException(404, f"break {break_id} not found")
    return ticket


@router.post("/{break_id}/triage", response_model=TriageResult)
def triage_break(break_id: str, c: Container = Depends(get_container)) -> TriageResult:
    ticket = get_break(break_id, c)
    try:
        return triage(c.llm, c.settings, ticket)
    except TriageError as exc:
        raise HTTPException(502, str(exc)) from exc
