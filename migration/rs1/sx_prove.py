"""Hand the restructured target functions to the sx1 prover (z3). Read-only use of ../sx1. usage: python sx_prove.py [wall_secs=600] [per_fn_secs=40]
Run from the sx1 folder as cwd:  cd ../sx1 && PYTHONDONTWRITEBYTECODE=1 python ../rs1/sx_prove.py"""
import sys, os, json, time, traceback
sys.dont_write_bytecode = True
sys.path.insert(0, os.getcwd())
import lowprio
from sem import *
import engine
from engine import run_function, Unsupported
from equiv import dyn_params, check_equiv
wall = float(sys.argv[1]) if len(sys.argv) > 1 else 600
per = float(sys.argv[2]) if len(sys.argv) > 2 else 40
D = json.load(open('data/terms.json')); P = json.load(open('../rs1/out/fnpairs.json'))
t00 = time.time(); out = []
for p in P:
    if not p['changed']: continue
    if time.time() - t00 > wall: out.append({'i': p['i'], 'lib': p['lib'], 'name': p['name'], 'final': 'NOT-RUN', 'why': 'wall budget'}); continue
    f = D['funcs'][p['i']]; prog = D['progs'][f['abs']]; rec = {'i': p['i'], 'lib': p['lib'], 'name': p['name']}
    t0 = time.time(); engine.DEADLINE[0] = t0 + per
    params = dyn_params(len(f['fn']['params']))
    try:
        RA = run_function(prog, f['fn'], params, bound=4); RB = run_function(prog, p['fnNew'], params, bound=4)
        eq = check_equiv(RA, RB, params, timeout_ms=int(per * 1000))
        rec.update({k: eq.get(k) for k in ('status', 'cuts', 'domain', 'active_cuts', 'witnesses')})
        s = eq.get('status')
        rec['final'] = ('PROVEN' if (eq.get('domain') == 'all' and not eq.get('active_cuts')) else 'BOUNDED') if s == 'equal' else ('DIFF-CANDIDATE' if s == 'diff' else 'UNKNOWN')
    except Unsupported as e: rec['final'] = 'UNKNOWN'; rec['why'] = 'unsupported: ' + str(e)[:120]
    except Exception as e: rec['final'] = 'UNKNOWN'; rec['why'] = 'error: ' + traceback.format_exc().splitlines()[-1][:150]
    rec['secs'] = round(time.time() - t0, 1); out.append(rec)
    json.dump(out, open('../rs1/out/sx_results.json', 'w'), default=str)
    print(rec['lib'], rec['name'], rec['final'], rec.get('why', ''), flush=True)
c = {}
for r in out: c[r['final']] = c.get(r['final'], 0) + 1
print(c)
