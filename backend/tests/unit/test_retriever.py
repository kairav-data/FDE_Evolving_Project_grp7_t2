def test_retrieves_ssi_sop_with_citation(retriever):
    cites = retriever.retrieve("counterparty sent a new SSI by email, do we need a call-back?")
    assert cites, "expected at least one citation"
    assert any(c.doc_id.startswith("SOP-001") for c in cites)
    assert all(c.section for c in cites)


def test_empty_query_returns_nothing(retriever):
    assert retriever.retrieve("the of and") == []
