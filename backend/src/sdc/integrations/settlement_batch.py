"""Legacy Settlement Core integration via batch file (Increment 3.4, SOP-010).

Settlement Core has no API. We write a pipe-delimited file to the inbox (S3 in Sprint 3, local
folder for now) and read a response file back from the outbox. Every line MUST carry an approver.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class BatchLine:
    trade_id: str
    action: str  # e.g. AMEND_SSI, FORCE_MATCH, CANCEL
    field: str
    new_value: str
    approved_by: str


class UnapprovedWriteError(ValueError):
    pass


def render_batch(batch_id: str, lines: list[BatchLine], on: date | None = None) -> str:
    for ln in lines:
        if not ln.approved_by:
            raise UnapprovedWriteError(f"line for {ln.trade_id} has no approver")
        if "|" in "".join([ln.trade_id, ln.action, ln.field, ln.new_value, ln.approved_by]):
            raise ValueError("pipe character not allowed in batch fields")
    d = (on or date.today()).strftime("%Y%m%d")
    out = [f"HDR|NORTHBRIDGE|{batch_id}|{d}|{len(lines)}"]
    out += [
        f"DTL|{ln.trade_id}|{ln.action}|{ln.field}|{ln.new_value}|{ln.approved_by}" for ln in lines
    ]
    out.append(f"TRL|{len(lines)}")
    return "\n".join(out) + "\n"


def write_batch(inbox: Path, batch_id: str, lines: list[BatchLine]) -> Path:
    inbox.mkdir(parents=True, exist_ok=True)
    path = inbox / f"{batch_id}.txt"
    path.write_text(render_batch(batch_id, lines), encoding="utf-8")
    return path


def mock_core_process(inbox: Path, outbox: Path) -> list[Path]:
    """Mock Settlement Core: ACCEPT lines with an approver, REJECT otherwise."""
    outbox.mkdir(parents=True, exist_ok=True)
    written = []
    for f in sorted(inbox.glob("*.txt")):
        resp = []
        for line in f.read_text(encoding="utf-8").splitlines():
            parts = line.split("|")
            if parts[0] == "DTL":
                ok = len(parts) == 6 and parts[5].strip() != ""
                resp.append(
                    f"{parts[1]}|{'ACCEPTED' if ok else 'REJECTED'}|"
                    f"{'' if ok else 'E01_NO_APPROVER'}"
                )
        out = outbox / f"{f.stem}.response.txt"
        out.write_text("\n".join(resp) + "\n", encoding="utf-8")
        written.append(out)
    return written


def read_response(path: Path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            trade_id, status, reason = line.split("|")
            rows.append({"trade_id": trade_id, "status": status, "reason": reason})
    return rows
