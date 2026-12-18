"""V1: ONE COMMAND from input to code change on a file.
   python3 v1_apply.py FILE.ts CKPT [ts|py] [K]
  1 read the file, lift each function (real lifter)  2 the model proposes K candidates  3 the checker runs the ORIGINAL code against each candidate (5,000 inputs, then 100,000)
  4 the first candidate that passes is printed into a NEW file (the input is never changed)  5 anything else is reported as CAN'T with the reason."""
import os, sys, json, math, subprocess, collections, time, tempfile
# LANG2 COPY: lifter = lang2/liftlib.js (via lang2/v1_extract.js), checker = lang2/verify_cands.js, printers = lang2/pyprint.py (Math calls).
# The learned model, its code and its move list come from ../model UNCHANGED (put first on the path), so old checkpoints work as before;
# the model cannot propose the new Math moves (it has 30 outputs), so functions with Math calls end as a visible CAN'T.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model'))
os.environ.setdefault('MCFG', '64,4,16,192,2,2'); os.environ.setdefault('NODE_PATH', (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/tsmeasure/tools/node_modules'))
import numpy as np, jax, jax.numpy as jnp, pickle
from model2 import *
from common2 import *
import evalutil2 as ev
file_, ckpt = sys.argv[1], sys.argv[2]; target = sys.argv[3] if len(sys.argv) > 3 else 'ts'; K = int(sys.argv[4]) if len(sys.argv) > 4 else 8
here = os.path.dirname(os.path.abspath(__file__)); tmp = os.path.join(tempfile.gettempdir(), 'v1_%d' % os.getpid()); os.makedirs(tmp, exist_ok=True)
def dec_num(o):
    if isinstance(o, dict):
        if '$num' in o: return float(o['$num'].replace('Infinity', 'inf'))
        return {k: dec_num(v) for k, v in o.items()}
    if isinstance(o, list): return [dec_num(v) for v in o]
    return o
def enc_obj(o):
    if isinstance(o, float) and not math.isfinite(o): return {'$num': 'NaN' if o != o else ('Infinity' if o > 0 else '-Infinity')}
    if isinstance(o, dict): return {k: enc_obj(v) for k, v in o.items()}
    if isinstance(o, list): return [enc_obj(v) for v in o]
    return o
subprocess.run(['node', os.path.join(here, 'v1_extract.js'), file_, tmp + '/fns.json'], check=True)
fns = dec_num(json.load(open(tmp + '/fns.json')))
todo = [i for i, f in enumerate(fns) if 'cant' not in f]
res = {i: {'status': "CAN'T", 'why': fns[i]['cant']} for i, f in enumerate(fns) if 'cant' in f}
if todo:
    p = jax.tree_util.tree_map(jnp.array, pickle.load(open(ckpt, 'rb'))); dec = make_decoder(96)
    n = len(todo); T = 192
    enc = np.zeros((n, T), np.int32); eord = np.zeros((n, T), np.int8); numv = np.full((n, T), np.nan, np.float32); ptp = np.full((n, 8), 2, np.int8)
    for r, i in enumerate(todo):
        f = fns[i]; et = enc_tokens(f['sig'], f['ret'], f['toks'])
        if len(et) > T or len(f['nums']) > MAXORD or len(f['ptypes']) > MAXP: res[i] = {'status': "CAN'T", 'why': 'function too long for this model'}; continue
        enc[r, :len(et)] = et; k = 0
        for j, w in enumerate(et):
            if w == NUMID: numv[r, j] = f['nums'][k]; eord[r, j] = k; k += 1
        for j, x in enumerate(f['ptypes']): ptp[r, j] = 0 if x == 'num' else 1
    ok_rows = [r for r, i in enumerate(todo) if i not in res]
    A = dict(enc=enc, eord=eord, numv=numv, ptypes=ptp)
    rows = np.repeat(ok_rows, K); temp = np.array([0.0 if q % K == 0 else 0.7 for q in range(len(rows))], np.float32)
    roots = np.array([0 if fns[todo[r]]['obj']['t'] == 'num' else 1 for r in rows], np.int32)
    om, op, sp, st = ev.decode_batch(dec, p, A, rows, T, roots, jax.random.PRNGKey(5), temp)
    cands = {}
    for q, r in enumerate(rows):
        i = todo[r]; f = fns[i]; L = int((om[q] >= 0).sum()); ms = []
        for k in range(L): ms.append(('LIT', float(f['nums'][int(eord[r][op[q, k]])])) if om[q, k] == LITID else (NAMES[om[q, k]], None))
        try: obj = moves_to_obj(ms, ['n' if x == 'num' else 'b' for x in f['ptypes']], 'n' if f['obj']['t'] == 'num' else 'b')
        except Exception: continue
        kk = json.dumps(enc_obj(obj), sort_keys=True); cands.setdefault(i, collections.OrderedDict()).setdefault(kk, obj)
    def run_node(rowsj, N, seed, maxc):
        json.dump(enc_obj(rowsj), open(tmp + '/vc_in.json', 'w'))
        subprocess.run(['node', os.path.join(here, 'verify_cands.js'), tmp + '/vc_in.json', tmp + '/vc_out.json', str(N), str(seed), str(maxc)], check=True, stdout=subprocess.DEVNULL)
        return json.load(open(tmp + '/vc_out.json'))
    ids = [i for i in todo if i not in res]
    rowsj = [dict(src=fns[i]['src'], ptypes=fns[i]['ptypes'], cands=[enc_obj(c) for c in cands.get(i, {}).values()], nums=fns[i]['nums']) for i in ids]
    flags = run_node(rowsj, 5000, 424242, 20000)
    first = {}
    for i, fl in zip(ids, flags):
        for j, x in enumerate(fl):
            if x: first[i] = list(cands[i].values())[j]; break
    ids2 = [i for i in ids if i in first]
    heavy = run_node([dict(src=fns[i]['src'], ptypes=fns[i]['ptypes'], cands=[enc_obj(first[i])], nums=fns[i]['nums']) for i in ids2], 100000, 99, 40000)
    for i, fl in zip(ids2, heavy):
        if fl and fl[0]: res[i] = {'status': 'REWRITTEN', 'obj': first[i]}
    for i in ids:
        if i not in res: res[i] = {'status': "CAN'T", 'why': 'no candidate passed the check against the original (%d tried)' % len(cands.get(i, {})) if cands.get(i) else 'model produced no legal candidate'}
# ---- printers: object -> code in the target language (the object is the same; only the printing differs)
def num_lit(v, py):
    if v != v: return 'math.nan' if py else 'NaN'
    if math.isinf(v): return ('math.inf' if v > 0 else '(-math.inf)') if py else ('Infinity' if v > 0 else '(-Infinity)')
    if v == 0 and math.copysign(1, v) < 0: return '(-0.0)' if py else '(-0)'
    return '(' + repr(float(v)) + ')' if py else '(' + (repr(int(v)) if v == int(v) and abs(v) < 1e21 else repr(v)) + ')'
def pr(t, names, py):
    k = t['k']
    if k == 'param': return names[t['i']]
    if k == 'num': return num_lit(t['v'], py)
    if k == 'bool': return ('True' if t['v'] else 'False') if py else ('true' if t['v'] else 'false')
    if k == 'neg': return '(-' + pr(t['a'], names, py) + ')'
    if k == 'not': return '(not ' + pr(t['a'], names, py) + ')' if py else '(!' + pr(t['a'], names, py) + ')'
    if k == 'bin':
        a, b = pr(t['a'], names, py), pr(t['b'], names, py)
        if py and t['o'] == '/': return '_div(%s, %s)' % (a, b)
        if py and t['o'] == '%': return '_mod(%s, %s)' % (a, b)
        return '(%s %s %s)' % (a, t['o'], b)
    if k == 'cmp':
        o = t['o']; o = ('==' if o == '===' else '!=') if py and o in ('===', '!==') else o
        return '(%s %s %s)' % (pr(t['a'], names, py), o, pr(t['b'], names, py))
    if k == 'ite':
        c, a, b = pr(t['c'], names, py), pr(t['a'], names, py), pr(t['b'], names, py)
        return '(%s if %s else %s)' % (a, c, b) if py else '(%s ? %s : %s)' % (c, a, b)
PYPRE = '''import math
def _div(a, b):
    try: return a / b
    except ZeroDivisionError:
        if a != a or a == 0: return math.nan
        return math.copysign(math.inf, a) * math.copysign(1.0, b)
def _mod(a, b):
    if b == 0 or a != a or b != b or math.isinf(a): return math.nan
    if math.isinf(b): return a
    return math.fmod(a, b)
'''
def print_fn(f, obj):
    names = f['pnames']
    if target == 'py':
        return 'def %s(%s):\n    return %s\n' % (f['name'], ', '.join(names), pr(obj, names, True))
    tn = {'number': 'number', 'boolean': 'boolean'}
    return '%sfunction %s(%s): %s {\n  return %s;\n}' % ('export ' if f['exported'] else '', f['name'], ', '.join('%s: %s' % (n, s) for n, s in zip(names, f['sig'])), f['ret'], pr(obj, names, False))
from pyprint import pr, num_lit, PYPRE   # lang2 printers (same text as above for the old language, plus Math calls)
text = open(file_, encoding='utf8').read()
if target == 'py':
    body = PYPRE + '\n'.join(print_fn(fns[i], res[i]['obj']) for i in sorted(res) if res[i]['status'] == 'REWRITTEN')
    outp = os.path.splitext(file_)[0] + '.v1out.py'
else:
    new = text
    for i in sorted(res, key=lambda i: -fns[i]['start']):
        if res[i]['status'] == 'REWRITTEN': new = new[:fns[i]['start']] + print_fn(fns[i], res[i]['obj']) + new[fns[i]['end']:]
    body = new; outp = os.path.splitext(file_)[0] + '.v1out.ts'
open(outp, 'w', encoding='utf8').write(body)
rep = [dict(name=f['name'], line=f['line'], **{k: v for k, v in res[i].items() if k != 'obj'}) for i, f in enumerate(fns)]
json.dump(rep, open(os.path.splitext(file_)[0] + '.v1report.json', 'w'), indent=1)
print('FILE %s -> %s' % (file_, outp))
for r in rep: print('  line %-4d %-12s %s %s' % (r['line'], r['name'], r['status'], r.get('why', '')))
