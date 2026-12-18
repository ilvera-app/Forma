def predict(actions, byte):
    flags = byte
    edges = ((1, 2, 2, 0), (1, 2, 2, 0), (1, 0, 0, 0))
    state = 0
    for action in actions:
        state = edges[state][action]
    rule = (['local', [], [0]], ['local', [], [1]], ['local', [6, 7, 5, 3, 4, 1, 2], [1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0, 1, 0, 1, 0, 1, 0, 0, 0]])[state]
    if rule[0] == 'local':
        code = sum(((flags >> j) & 1) << i for i, j in enumerate(rule[1]))
        return rule[2][code]
    index = 0
    for k, row in enumerate(rule[1]):
        index = row[index][(flags >> k) & 1]
    return index
