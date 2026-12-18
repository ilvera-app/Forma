"""lp1/learn.py: a tiny gradient-boosted regression-tree model (numpy only) used for Q(state, action) of the optional skills.
Input x = node-state features (mind.FEATS) + action flag (0 = do the skill, 1 = skip it). Target = return-to-go of the node:
final node reward (gate pass, proof, typed form, flagged bug) minus lambda * seconds spent from this decision on."""
import json
import numpy as np


def fit_tree(X, r, depth, min_leaf):
    """greedy regression tree; returns nested dict"""
    def build(idx, d):
        v = float(r[idx].mean())
        if d == 0 or len(idx) < 2 * min_leaf:
            return dict(v=v)
        best = None
        base = ((r[idx] - v) ** 2).sum()
        for j in range(X.shape[1]):
            xs = X[idx, j]
            vals = np.unique(xs)
            if len(vals) < 2:
                continue
            ths = (vals[:-1] + vals[1:]) / 2
            if len(ths) > 24:
                ths = ths[np.linspace(0, len(ths) - 1, 24).astype(int)]
            for t in ths:
                m = xs <= t
                nl = m.sum()
                if nl < min_leaf or len(idx) - nl < min_leaf:
                    continue
                a, b = r[idx][m], r[idx][~m]
                sse = ((a - a.mean()) ** 2).sum() + ((b - b.mean()) ** 2).sum()
                if best is None or sse < best[0]:
                    best = (sse, j, float(t), m)
        if best is None or best[0] >= base - 1e-12:
            return dict(v=v)
        _, j, t, m = best
        return dict(j=j, t=t, l=build(idx[m], d - 1), r=build(idx[~m], d - 1))
    return build(np.arange(len(r)), depth)


def pred_tree(t, x):
    while 'j' in t:
        t = t['l'] if x[t['j']] <= t['t'] else t['r']
    return t['v']


def fit(X, y, rounds=60, lr=0.15, depth=3, min_leaf=3):
    X = np.asarray(X, float); y = np.asarray(y, float)
    base = float(y.mean()); F = np.full(len(y), base); trees = []
    for _ in range(rounds):
        r = y - F
        if np.abs(r).max() < 1e-9:
            break
        t = fit_tree(X, r, depth, min_leaf)
        trees.append(t)
        F += lr * np.array([pred_tree(t, x) for x in X])
    return dict(base=base, lr=lr, trees=trees)


def predict(m, x):
    return m['base'] + m['lr'] * sum(pred_tree(t, x) for t in m['trees'])


def q(m, x):
    """(Q(do), Q(skip)) for one feature vector x (without the action flag)"""
    return predict(m, list(x) + [0.0]), predict(m, list(x) + [1.0])


def load(path):
    return json.load(open(path))
