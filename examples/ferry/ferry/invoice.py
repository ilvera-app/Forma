from ferry.wait import billable
from ferry.fees import charge


def invoice(minutes, ceiling, rate):
    return charge(billable(minutes, ceiling), rate)
