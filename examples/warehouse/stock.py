"""The charge includes a daily storage fee and a closing inventory fee."""


def storage_charge(changes):
    available = 0
    charge = 0
    for change in changes:
        available += change
        charge += 3 * available
    return charge + 2 * available


assert storage_charge([]) == 0
assert storage_charge([1]) == 5
assert storage_charge([2, 1]) == 21
assert storage_charge([3, -1, 4]) == 45
