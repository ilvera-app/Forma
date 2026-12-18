import numpy as np, jax, jax.numpy as jnp, pickle, time, json, sys, math
import os
os.environ.setdefault('MCFG', '64,4,16,192,2,2')
from model2 import *
from common2 import *
import evalutil2 as evalutil
name = sys.argv[1] if len(sys.argv) > 1 else 'run1'
p = jax.tree_util.tree_map(jnp.array, pickle.load(open('ckpt2_%s.pkl' % name, 'rb')))
dec = make_decoder(96)
R = {}
def load(n): return dict(np.load('data/v2_%s.npz' % n)), pickle.load(open('data/v2_%s.meta.pkl' % n, 'rb'))
# 1. held-out synthetic, same style as training (never seen in training)
A, M = load('test'); res = evalutil.run_set(dec, p, A, M); R['heldout'] = evalutil.summarize(res, 'held-out, same kind (unseen)')
# 2. held-out BIGGER functions (depth 5-6, never in training; those beyond the model size limit counted as failures)
A, M = load('large'); res = evalutil.run_set(dec, p, A, M); r = evalutil.summarize(res, 'held-out, bigger (unseen, fit limit)')
tot = 3000; R['large'] = r; R['large_all'] = dict(sem=r['sem'] * r['n'] / tot, exact=r['exact'] * r['n'] / tot)
print('   (of 3000 big functions made, %d are beyond the size limit of the model or were seen in training; counting all 3000: same object %.1f%%)' % (3000 - r['n'], 100 * R['large_all']['exact']))
# 3. the real functions
A, M = load('real'); res = evalutil.run_set(dec, p, A, M, want_objs=True)
R['real'] = evalutil.summarize(res, 'REAL date-fns/etc functions (all 180)')
seen = [i for i, m in enumerate(M) if m['seen']]; unseen = [i for i, m in enumerate(M) if not m['seen']]
R['real_unseen'] = evalutil.summarize([res[i] for i in unseen], '   real, not identical to training')
R['real_seen'] = evalutil.summarize([res[i] for i in seen], '   real, identical text in training')
# dump for the node bit-exact DIFF
rows = []
for i, m in enumerate(M):
    r = res[i]
    rows.append(dict(name=m.get('name', ''), src=m['src'], ptypes=m['ptypes'], truth=m['obj'], model=(r['obj'] if r['legal'] else None)))
json.dump(rows, open('/tmp/model_real.json', 'w'), default=lambda v: {'$num': str(v)})
def enc_obj(o):
    if isinstance(o, float) and not math.isfinite(o): return {'$num': 'NaN' if o != o else ('Infinity' if o > 0 else '-Infinity')}
    if isinstance(o, dict): return {k: enc_obj(v) for k, v in o.items()}
    if isinstance(o, list): return [enc_obj(v) for v in o]
    return o
json.dump(enc_obj(rows), open('/tmp/model_real.json', 'w'))
json.dump(R, open('final_eval2_%s.json' % name, 'w'), indent=1)
bad = [(M[i]['src'], res[i]) for i in range(len(M)) if not res[i]['exact']]
print('real functions where the object differs from the lifter:', len(bad))
for s, r in bad[:5]: print('  ', s[:90].replace('\n', ' '), '| legal', r['legal'], 'behaviour same', r['sem'])
