"""The contract charges a nightly rate and a separate closing fee."""


def storage_charge(changes):
    available = 0
    charge = 0
    for change in changes:
        available += change
        charge += 3 * available
    return charge + 2 * available
