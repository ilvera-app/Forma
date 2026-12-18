from ledger import units_received


def test_deliveries():
    assert units_received([6, -2, 1]) == 7
    assert units_received([]) == 0
    assert units_received([8, 2, 3]) == 13
    assert units_received([-4, 0]) == 0
