from warehouse.invoices import storage_charge


def test_invoices():
    assert storage_charge([]) == 0
    assert storage_charge([1]) == 5
    assert storage_charge([2, 1]) == 21
    assert storage_charge([3, -1, 4]) == 45
