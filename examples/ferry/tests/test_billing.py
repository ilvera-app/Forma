from ferry.wait import billable
from ferry.fees import charge
from ferry.invoice import invoice


def test_billable():
    assert billable(2, 8) == 2
    assert billable(8, 2) == 2
    assert billable(0, 9) == 0
    assert billable(7, 7) == 7


def test_charge():
    assert charge(4, 2) == 8
    assert charge(7, 3) == 21
    assert charge(0, 5) == 0


def test_invoice():
    assert invoice(7, 3, 5) == 15
    assert invoice(2, 6, 4) == 8
    assert invoice(0, 10, 4) == 0
