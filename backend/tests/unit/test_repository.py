def test_data_pack_sizes(repo):
    assert repo.count_breaks() == 300
    assert len(repo._trades) == 5000
    assert len(repo._ssi) == 150


def test_lookup_trade_and_ssi(repo):
    ticket = repo.list_breaks(limit=1)[0]
    trade = repo.get_trade(ticket.trade_id)
    assert trade is not None and trade.counterparty_id == ticket.counterparty_id
    assert repo.get_ssi(trade.counterparty_id) is not None


def test_eval_labels_not_exposed(repo):
    for emails in repo._emails.values():
        assert all("kind" not in e for e in emails)
