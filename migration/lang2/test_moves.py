"""TEST_MOVES (lang2): the move list with the 9 Math moves.
1 the 30 old moves keep their names, ids, types (old checkpoints stay valid)
2 legality: each Math move is legal ONLY in a number hole, its children are number holes; illegal applies raise
3 round trip object -> moves -> object (same object) for every lifted function given; old functions give the SAME moves as the old moves.py
4 random legal move sequences (Builder picks only legal moves) always give a type-correct object; written out for the printer diff test
   python test_moves.py LIFTED.json [LIFTED2.json ...] --random N OUT.json"""
import sys, os, json, math, random, importlib.util
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
import moves as M
from pyprint import dec_num, print_ts
spec = importlib.util.spec_from_file_location('old_moves', os.path.join(here, '..', 'model', 'moves.py')); O = importlib.util.module_from_spec(spec); spec.loader.exec_module(O)
fails = []
def check(cond, what):
    if not cond: fails.append(what)
# 1 old moves unchanged
check(M.NAMES[:30] == O.NAMES, 'old move names/order changed')
check(all(M.MOVES[n] == O.MOVES[n] for n in O.NAMES), 'old move types changed')
NEW = ['FLOOR', 'CEIL', 'ROUND', 'TRUNC', 'ABS', 'SIGN', 'SQRT', 'MIN', 'MAX']
check(M.NAMES[30:] == NEW and M.NM == 39, 'new moves not appended at the end')
# 2 legality
nleg = 0
for root in ('n', 'b'):
    for ptypes in (['n'], ['b'], ['n', 'b'], ['b', 'n']):
        for name in NEW:
            b = M.Builder(root, ptypes)
            check(b.legal(name) == (root == 'n'), 'legal(%s) in %s hole wrong' % (name, root)); nleg += 1
            if root == 'b':
                try: b.apply(name); fails.append('illegal %s applied in b hole' % name)
                except ValueError: pass
            else:
                b.apply(name)
                check(b.stack == ['n'] * len(M.MOVES[name][1]), 'children of %s are not number holes' % name)
                # a boolean parameter is never legal inside a Math call
                for i, t in enumerate(ptypes): check(b.legal('P%d' % i) == (t == 'n'), 'param P%d (%s) legality inside %s' % (i, t, name))
                check(not b.legal('TRUE') and not b.legal('LT'), 'boolean move legal inside ' + name)
args = sys.argv[1:]
rnd_n, rnd_out = None, None
if '--random' in args:
    k = args.index('--random'); rnd_n, rnd_out = int(args[k + 1]), args[k + 2]; args = args[:k]
# 3 round trip
ntrip = nsame_old = nold = 0
for path in args:
    rows = dec_num(json.load(open(path, encoding='utf8')))
    for r in rows:
        if 'obj' not in r: continue
        obj = r['obj']; pt = ['n' if t == 'num' else 'b' for t in obj['ptypes']]; root = 'n' if obj['body']['t'] == 'num' else 'b'
        mv = M.obj_to_moves(obj['body'])
        back = M.moves_to_obj(mv, pt, root)
        check(M.same_obj(back, obj['body']), 'round trip differs: %s' % r.get('name')); ntrip += 1
        check(M.size(obj['body']) == len(mv), 'size != number of moves: %s' % r.get('name'))
        try:
            old = O.obj_to_moves(obj['body']); nold += 1
            check(old == mv, 'old functions give different moves: %s' % r.get('name')); nsame_old += old == mv
        except (ValueError, KeyError): pass      # uses a Math call: the old move list cannot express it
# 4 random legal objects are type-correct
def typeok(t):
    k = t['k']
    if k == 'param' or k == 'num' or k == 'bool': return True
    kids = [t[c] for c in ('c', 'a', 'b') if c in t]
    if not all(typeok(x) for x in kids): return False
    if k == 'call': return t['t'] == 'num' and all(x['t'] == 'num' for x in kids)
    if k == 'neg': return t['a']['t'] == 'num' and t['t'] == 'num'
    if k == 'not': return t['a']['t'] == 'bool' and t['t'] == 'bool'
    if k == 'bin': return t['a']['t'] == 'num' and t['b']['t'] == 'num' and t['t'] == 'num'
    if k == 'cmp': return t['a']['t'] == t['b']['t'] and t['t'] == 'bool'
    if k == 'ite': return t['c']['t'] == 'bool' and t['a']['t'] == t['b']['t'] == t['t']
    return False
nrand = 0; out = []
if rnd_n:
    R = random.Random(7)
    LITS = [0.0, 1.0, 2.0, 3.0, 0.5, 10.0, 100.0, 1.5, 7.0, 0.1, 1e15]
    for q in range(rnd_n):
        pt = [R.choice('nnb') for _ in range(R.randint(1, 3))]; root = R.choice('nnnb')
        while True:
            b = M.Builder(root, pt); ms = []
            while not b.done() and len(ms) < 40:
                legal = [n for n in M.NAMES if b.legal(n)]
                leaves = [n for n in legal if not M.MOVES[n][1]]
                calls = [n for n in legal if n in NEW]
                if len(ms) > 14 and leaves: pick = R.choice(leaves)                      # finish
                elif calls and R.random() < 0.45: pick = R.choice(calls)                 # lean on the new moves
                else: pick = R.choice(legal)
                v = R.choice(LITS) if pick == 'LIT' else (R.choice([math.inf, -math.inf]) if pick == 'INF' else None)
                b.apply(pick, v); ms.append((pick, v))
            if b.done() and any(m in NEW for m, _ in ms): break
        obj = M.moves_to_obj(ms, pt, root)
        check(typeok(obj), 'random legal object not type-correct #%d' % q); nrand += 1
        ptypes = ['num' if t == 'n' else 'bool' for t in pt]
        names = ['p%d' % i for i in range(len(pt))]
        src = print_ts('g%d' % q, names, ['number' if t == 'n' else 'boolean' for t in pt], 'number' if root == 'n' else 'boolean', obj)
        out.append({'name': 'g%d' % q, 'src': src, 'obj': {'nparams': len(pt), 'ptypes': ptypes, 'body': obj}})
    def enc(o):
        if isinstance(o, float) and not math.isfinite(o): return {'$num': 'NaN' if o != o else ('Infinity' if o > 0 else '-Infinity')}
        if isinstance(o, dict): return {k: enc(v) for k, v in o.items()}
        if isinstance(o, list): return [enc(v) for v in o]
        return o
    json.dump(enc(out), open(rnd_out, 'w', encoding='utf8'))
print('legality checks %d | round trips %d | old functions with identical moves %d of %d | random legal objects type-correct %d' % (nleg, ntrip, nsame_old, nold, nrand - sum('random legal' in f for f in fails)))
print('TEST_MOVES FAILURES', len(fails)); [print('  ', f) for f in fails[:20]]
