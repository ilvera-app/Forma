"""Hand-written Python port of tests/t14_literals.ts."""
ORDER = ['N', 'E', 'S', 'W']
RANK = {'debug': 0, 'info': 1, 'warn': 2, 'error': 3}


def turn(d, right):
    i = ORDER.index(d)
    return ORDER[(i + (1 if right else 3)) % 4]


def opposite(d):
    return turn(turn(d, True), True)


def should_log(level, mn):
    return RANK[level] >= RANK[mn]


def step(d, x, y):
    if d == 'N':
        return [x, y - 1]
    if d == 'S':
        return [x, y + 1]
    if d == 'E':
        return [x + 1, y]
    return [x - 1, y]
