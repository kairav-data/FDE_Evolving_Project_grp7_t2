from datetime import date

import pytest

from sdc.integrations.settlement_batch import (
    BatchLine,
    UnapprovedWriteError,
    mock_core_process,
    read_response,
    render_batch,
    write_batch,
)

LINE = BatchLine("T2026000001", "AMEND_SSI", "custodian_bic", "ATLCGB2LXXX", "analyst2")


def test_render_format():
    out = render_batch("B001", [LINE], on=date(2026, 12, 30)).splitlines()
    assert out[0] == "HDR|NORTHBRIDGE|B001|20261230|1"
    assert out[1] == "DTL|T2026000001|AMEND_SSI|custodian_bic|ATLCGB2LXXX|analyst2"
    assert out[-1] == "TRL|1"


def test_unapproved_line_rejected():
    with pytest.raises(UnapprovedWriteError):
        render_batch("B002", [BatchLine("T1", "AMEND_SSI", "f", "v", "")])


def test_round_trip(tmp_path):
    inbox, outbox = tmp_path / "in", tmp_path / "out"
    write_batch(inbox, "B003", [LINE])
    [resp] = mock_core_process(inbox, outbox)
    assert read_response(resp) == [{"trade_id": "T2026000001", "status": "ACCEPTED", "reason": ""}]
