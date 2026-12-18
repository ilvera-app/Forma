"""PROPOSE -> CHECK -> (retry) -> ACCEPT or CAN'T.   python3 retry_eval.py ckpt set K temp"""
import numpy as np, jax, jax.numpy as jnp, pickle, json, math, subprocess, sys, os, time, collections
os.environ.setdefault('MCFG', '64,4,16,192,2,2')
from model2 import *
from common2 import *
import evalutil2 as ev
name, which, K, TEMP = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4])
LIMIT = int(sys.argv[5]) if len(sys.argv) > 5 else None
p = jax.tree_util.tree_map(jnp.array, pickle.load(open('ckpt2_%s.pkl' % name, 'rb'))); dec = make_decoder(96)
A = dict(np.load('data/v2_%s.npz' % which)); M = pickle.load(open('data/v2_%s.meta.pkl' % which, 'rb'))
if LIMIT: sel = np.arange(0, len(M), max(1, len(M) // LIMIT))[:LIMIT]; A = {k: v[sel] for k, v in A.items()}; M = [M[i] for i in sel]
n = len(M); order = np.argsort(A['tlen']); EB = max(1, 128 // K); cands = [None] * n; t0 = time.time()
def enc_obj(o):
    if isinstance(o, float) and not math.isfinite(o): return {'$num': 'NaN' if o != o else ('Infinity' if o > 0 else '-Infinity')}
    if isinstance(o, dict): return {k: enc_obj(v) for k, v in o.items()}
    if isinstance(o, list): return [enc_obj(v) for v in o]
    return o
key = jax.random.PRNGKey(5)
for s in range(0, n, EB):
    ex = order[s:s + EB]; rows = np.repeat(ex, K); T = 64 if A['tlen'][ex].max() <= 64 else 192
    temp = np.array([0.0 if r % K == 0 else TEMP for r in range(len(rows))], np.float32)
    roots = np.array([0 if M[i]['root'] == 'n' else 1 for i in rows], np.int32)
    key, sub = jax.random.split(key)
    om, op, sp, st = ev.decode_batch(dec, p, A, rows, T, roots, sub, temp)
    for e in ex:
        seen = collections.OrderedDict()
        for r in range(len(rows)):
            if rows[r] != e: continue
            L = int((om[r] >= 0).sum()); ms = []
            for k in range(L): ms.append(('LIT', float(M[e]['nums'][int(A['eord'][e][op[r, k]])])) if om[r, k] == LITID else (NAMES[om[r, k]], None))
            try: obj = moves_to_obj(ms, M[e]['ptypes'], M[e]['root'])
            except (ValueError, KeyError, IndexError): continue
            kk = json.dumps(enc_obj(obj), sort_keys=True)
            if kk not in seen: seen[kk] = [obj, 0, r % K == 0]
            seen[kk][1] += 1
        lst = sorted(seen.values(), key=lambda v: (not v[2], -v[1]))      # greedy first, then by how often sampled
        cands[e] = [v[0] for v in lst]
t_dec = time.time() - t0
def run_node(rows, N, seed, maxc):
    json.dump(enc_obj(rows), open('/tmp/vc_in.json', 'w'))
    subprocess.run(['node', 'verify_cands.js', '/tmp/vc_in.json', '/tmp/vc_out.json', str(N), str(seed), str(maxc)], check=True, stdout=subprocess.DEVNULL, env=dict(os.environ, NODE_PATH=(__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/tsmeasure/tools/node_modules')))
    return json.load(open('/tmp/vc_out.json'))
t1 = time.time()
rows = [dict(src=M[i]['src'], ptypes=M[i]['ptypes'], cands=[enc_obj(c) for c in cands[i]], nums=M[i]['nums']) for i in range(n)]
flags = run_node(rows, int(os.environ.get('N1', '5000')), 424242, 20000)
t_ver = time.time() - t1
acc = [None] * n; tries = []
for i in range(n):
    for j, f in enumerate(flags[i]):
        if f: acc[i] = j; break
# heavy second check, different seed, on the accepted candidates
rows2 = [dict(src=M[i]['src'], ptypes=M[i]['ptypes'], cands=[enc_obj(cands[i][acc[i]])] if acc[i] is not None else [], nums=M[i]['nums']) for i in range(n)]
heavy = run_node(rows2, int(os.environ.get('N2', '100000')), 99, 40000)
dbg = []
for i in range(n):
    if cands[i] and acc[i] is None and same_obj(cands[i][0], M[i]['obj']): dbg.append(M[i]['src'])
print('  lifter-equal greedy answers rejected by the checker:', len(dbg))
for d in dbg[:int(os.environ.get('SHOWDBG', '0'))]: print('   ---'); print(d)
st = collections.Counter()
for i in range(n):
    if not cands[i]: st['no legal candidate at all'] += 1; continue
    if acc[i] is None: st["can't (no candidate passed)"] += 1; continue
    ex = same_obj(cands[i][acc[i]], M[i]['obj']); hv = heavy[i][0]
    tries.append(acc[i] + 1)
    if ex and hv: st['accepted, same object as lifter'] += 1
    elif ex and not hv: st['accepted, same object as lifter but heavy test disagrees with original (lifter/evaluator issue)'] += 1
    elif hv: st['accepted, different object, same behaviour (heavy test)'] += 1
    else: st['ACCEPTED WRONG (heavy test finds a difference)'] += 1
g_ex = sum(1 for i in range(n) if cands[i] and same_obj(cands[i][0], M[i]['obj']) )
print('set %s: %d functions, %d candidates each (1 greedy + %d sampled at temperature %.2f)' % (which, n, K, K - 1, TEMP))
print('  greedy alone, same object as lifter: %.1f%%' % (100 * g_ex / n))
for k, v in sorted(st.items(), key=lambda kv: -kv[1]): print('  %5.1f%%  %s' % (100 * v / n, k))
if tries: print('  average candidates checked before accepting: %.2f' % (sum(tries) / len(tries)))
print('  time: decode %.1fs, node checks %.1fs' % (t_dec, t_ver))
json.dump({k: v / n for k, v in st.items()}, open('retry_%s_%s_K%d.json' % (name, which, K), 'w'))
