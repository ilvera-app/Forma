"""summ_grid.py: tables + curve fits from gpu/runs. usage: python summ_grid.py"""
import json, os, numpy as np
from scipy.optimize import curve_fit
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'runs')
M = ['m1', 'm2', 'm3', 'm4']; D = ['d50k', 'd200k', 'dall']; DN = {'d50k': 50000, 'd200k': 200000, 'dall': 458258}
def fin(tag):
    p = os.path.join(R, 'c_%s.pt.json' % tag)
    return json.load(open(p))['final'] if os.path.exists(p) else None
def loop(tag):
    p = os.path.join(R, 'loop_%s.jsonl' % tag)
    if not os.path.exists(p): return None
    n = b = r = w = ro = 0
    for l in open(p):
        x = json.loads(l); n += 1; ro += x['n_roots']; b += x['built']; r += x['right']; w += x['wrong']
    return dict(proj=n, roots=ro, built=b, right=r, wrong=w)
def ev(tag):
    p = os.path.join(R, 'ev_%s.jsonl.sum.json' % tag)
    return json.load(open(p)) if os.path.exists(p) else None
print('## held-out token loss (nats per step; teacher forced, 1400 held-out concepts) / token accuracy')
print('| model | params | ' + ' | '.join(D) + ' |'); print('|---|---|' + '---|' * len(D))
P = {}
for m in M:
    row = []
    for d in D:
        f = fin('%s_%s' % (m, d))
        if f: P[m] = f['params']; row.append('%.3f / %.3f' % (f['held']['loss'], f['held']['acc']))
        else: row.append('-')
    print('| %s | %s | %s |' % (m, P.get(m, '?'), ' | '.join(row)))
print('\n## held-out loss by size bucket (data = dall)')
print('| model | <=4 | 5-7 | 8-12 | 13-20 | train secs |'); print('|---|---|---|---|---|---|')
for m in M:
    f = fin('%s_dall' % m)
    if f: print('| %s | %s | %.0f |' % (m, ' | '.join('%.3f' % f['held']['loss_b%d' % b] for b in range(4)), f['train_secs']))
print('\n## whole project, learned decoder only (hand pool OFF): right / built / roots (WRONG)')
print('| model | ' + ' | '.join(D) + ' |'); print('|---|' + '---|' * len(D))
for m in M:
    row = []
    for d in D:
        l = loop('%s_%s' % (m, d)); row.append('%d / %d / %d (%d)' % (l['right'], l['built'], l['roots'], l['wrong']) if l else '-')
    print('| %s | %s |' % (m, ' | '.join(row)))
l = loop('netB_np'); print('reference net_B (numpy, E114a setup, this run):', l)
print('\n## held-out sampling-loop correct % (data = dall; n items per bucket)')
for m in M:
    e = ev('%s_dall' % m)
    if e: print(m, 'overall %.1f%%' % (100 * e['correct']), ' '.join('b%d %.1f%% (n=%d)' % (b, 100 * e['b%d' % b][0], e['b%d' % b][1]) for b in range(4)))
print('\n## fits')
pw = lambda x, a, al, c: c + a * np.power(x, -al)
def fit(xs, ys, name):
    xs = np.array(xs, float); ys = np.array(ys, float)
    try:
        p, _ = curve_fit(pw, xs / xs[0], ys, p0=[0.5, 0.5, ys.min() * 0.8], bounds=([0, 0.01, 0], [10, 3, ys.min()]), maxfev=20000)
        res = ys - pw(xs / xs[0], *p); print('%s: loss = %.3f + %.3f * (x/x0)^-%.2f ; floor c=%.3f ; max resid %.4f ; last-step gain %.4f' % (name, p[2], p[0], p[1], p[2], np.abs(res).max(), ys[-2] - ys[-1]))
        return p
    except Exception as e: print(name, 'fit failed', e)
xs = [P[m] for m in M if m in P and fin('%s_dall' % m)]; ys = [fin('%s_dall' % m)['held']['loss'] for m in M if m in P and fin('%s_dall' % m)]
if len(xs) >= 3: fit(xs, ys, 'loss vs params (data=all)')
for m in M:
    ds = [d for d in D if fin('%s_%s' % (m, d))]
    if len(ds) == 3: fit([DN[d] for d in ds], [fin('%s_%s' % (m, d))['held']['loss'] for d in ds], 'loss vs data (%s)' % m)
