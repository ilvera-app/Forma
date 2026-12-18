"""eval_m3.py: M3 = solve rate of the net + checker on HELD-OUT synthetic items of the MG2 generator (never trained on).
usage: python eval_m3.py NET HELD.pkl OUT.json [K R limit]
Solved = the candidate fits all rows of the item AND agrees with the true program on a FRESH sample (200 rows, other seed)."""
import sys, os, json, pickle, random, time
os.environ.setdefault('OMP_NUM_THREADS', '2'); os.environ.setdefault('W2_VOCAB', (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/w2/data/vocab/vocab_w2.json'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import realise2 as R2, m16lib as L
from common import idle
net, held, outp = sys.argv[1], sys.argv[2], sys.argv[3]
K = int(sys.argv[4]) if len(sys.argv) > 4 else 96; RR = int(sys.argv[5]) if len(sys.argv) > 5 else 4; LIM = int(sys.argv[6]) if len(sys.argv) > 6 else 10 ** 9
idle(); R = R2.Realiser(net, K=K, HR=RR, seed=5)
items = pickle.load(open(held, 'rb'))[:LIM]
def fam(tr):
    s = L.show(tr)
    f = []
    if 'SELF#' in s: f.append('recursion')
    if 'foldc' in s or 'somec' in s or 'everyc' in s or 'findic' in s: f.append('loop-chars')
    if 'foldn' in s or 'somen' in s or 'everyn' in s or 'findin' in s: f.append('loop-range')
    if 'fold:' in s: f.append('loop-list')
    if any(x in s for x in ('some:', 'every:', 'findi:', 'find:', 'somec', 'everyc', 'findic', 'somen', 'everyn', 'findin')): f.append('early-exit')
    if any(x in s for x in ('tonum', 'tostr', 'P:s_pad', 'P:s_repeat')): f.append('coercion-strings')
    if any(x in s for x in ('mget', 'mset', 'mhas', 'msize', 'mkeys', 'sadd', 'shas', 'ssize', 'svals', 'mnew', 'snew')): f.append('map-set')
    return f or ['other']
res = []; t0 = time.time()
for n, it in enumerate(items):
    names = [a for a, _ in it['scope']]; ks = [k for _, k in it['scope']]; ok = it['out']
    try: e, tr = R.decode(names, ks, ok, it['rows'], 'm3_%d' % n, HR=RR, K=K)
    except Exception as ex:
        print('server error at item', n, str(ex)[:60], flush=True); R.srv.close(); from srv import Srv; R.srv = Srv(); e, tr = None, None
    solved = False; ident = False
    if e is not None:
        smp = R.srv.call('sample', keys=ks, n=200, seed=77777 + n, extra=[], strs=[])['rows']
        a = R.srv.call('eval', names=names, cand=e, rows=smp)['outs']; b = R.srv.call('eval', names=names, cand=it['expr'], rows=smp)['outs']
        solved = all(json.dumps(x, sort_keys=True) == json.dumps(y, sort_keys=True) for x, y in zip(a, b))
        ident = L.show(tr) == L.show(it['tree'])
    res.append(dict(i=n, fam=fam(it['tree']), solved=solved, fits=e is not None, same_tree=ident, tree=L.show(it['tree'])[:200], found=L.show(tr)[:200] if tr else None))
    if n % 20 == 0: print(n, len(items), sum(r['solved'] for r in res), round(time.time() - t0), 's', flush=True)
R.close()
fams = {}
for r in res:
    for f in r['fam']:
        d = fams.setdefault(f, [0, 0]); d[0] += 1; d[1] += r['solved']
out = dict(n=len(res), solved=sum(r['solved'] for r in res), fits=sum(r['fits'] for r in res), fam=fams, rows=res)
json.dump(out, open(outp, 'w'), indent=1)
print('SOLVED', out['solved'], '/', out['n'], 'fits', out['fits'], 'by family', fams)
