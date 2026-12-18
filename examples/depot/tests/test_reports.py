from warehouse.reports import stock_days


def test_stock_days():
    assert stock_days([]) == 0
    assert stock_days([1]) == 1
    assert stock_days([2, 1]) == 5
    assert stock_days([3, -1, 4]) == 11
    assert stock_days([1, 1, 1, -1]) == 8
