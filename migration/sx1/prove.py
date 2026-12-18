"""usage: python prove.py <func index> <mode: simp|mut|unsafe|model> [bound] [budget_secs]
Runs the symbolic executor on A and on variants B, checks equivalence with z3, re-runs in node, writes data/out/<mode>_<i>.json"""
import lowprio, sys, json, time, subprocess, os, traceback
from sem import *
import engine
from engine import run_function, Unsupported
from equiv import dyn_params, check_equiv, base_consts
import transform as T
from modelcheck import check_cases

i = int(sys.argv[1]); mode = sys.argv[2]
bound = int(sys.argv[3]) if len(sys.argv) > 3 else 4
budget = float(sys.argv[4]) if len(sys.argv) > 4 else 280
t_start = time.time(); engine.DEADLINE[0] = t_start + budget
D = json.load(open('data/terms.json')); f = D['funcs'][i]; prog = D['progs'][f['abs']]; fnA = f['fn']
os.makedirs('data/out', exist_ok=True)
outp = 'data/out/%s_%d.json' % (mode, i)
res = {'i': i, 'lib': f['lib'], 'name': f['name'], 'mode': mode, 'bound': bound, 'variants': []}
params = dyn_params(len(fnA['params']))

def save():
    json.dump(res, open(outp, 'w'))

try:
    t0 = time.time()
    RA = run_function(prog, fnA, params, bound=bound)
    res['A'] = {'status': 'ok', 'paths': len(RA['paths']), 'cuts': len(RA['cuts']), 'secs': round(time.time() - t0, 1)}
except Unsupported as e:
    res['A'] = {'status': 'unsupported', 'why': str(e)}; save(); sys.exit(0)
except Exception as e:
    res['A'] = {'status': 'error', 'why': traceback.format_exc().splitlines()[-1][:200]}; save(); sys.exit(0)

ref = json.load(open('data/ref.json', encoding='utf-8'))[i]
res['model'] = check_cases(RA, params, ref['cases'])
save()
if mode == 'model': sys.exit(0)
variants = []
fnS = T.simplify_fn(fnA)
res['simp_changed'] = fnS != fnA
if fnS != fnA: variants.append({'kind': 'simp', 'rule': 'simplify', 'site': 0, 'fn': fnS})
import random
mv = T.enumerate_variants(fnA, T.MUT, 'mut', per_rule=1, seed=100 + i); random.Random(i).shuffle(mv); variants += mv[:4]
uv = T.enumerate_variants(fnA, T.UNSAFE, 'unsafe', per_rule=1, seed=i); random.Random(i + 1).shuffle(uv); variants += uv[:3]

jobs = []
for vi, v in enumerate(variants):
    rec = {'kind': v['kind'], 'rule': v['rule'], 'site': v['site'], 'id': '%d_%s_%d' % (i, mode, vi)}
    if time.time() > engine.DEADLINE[0]:
        rec['status'] = 'unknown'; rec['why'] = 'time budget'; res['variants'].append(rec); continue
    t0 = time.time()
    try:
        RB = run_function(prog, v['fn'], params, bound=bound)
        eq = check_equiv(RA, RB, params, timeout_ms=30000)
        rec.update(eq)
        rec['pathsB'] = len(RB['paths'])
    except Unsupported as e:
        rec['status'] = 'unknown'; rec['why'] = 'unsupported in B: ' + str(e)
    except Exception as e:
        rec['status'] = 'unknown'; rec['why'] = 'error: ' + traceback.format_exc().splitlines()[-1][:160]
    rec['secs_check'] = round(time.time() - t0, 1)
    res['variants'].append(rec)
    nrand = 400 if v['kind'] == 'simp' else 1500
    jobs.append({'id': rec['id'], 'i': i, 'fnB': v['fn'], 'witnesses': rec.get('witnesses', []), 'nrand': nrand})
    save()
# node re-check (one call)
if jobs:
    jp = 'data/out/jobs_%s_%d.json' % (mode, i); op = 'data/out/rc_%s_%d.json' % (mode, i)
    json.dump(jobs, open(jp, 'w'))
    try:
        subprocess.run(['node', 'recheck.mjs', jp, op], timeout=900, capture_output=True)
        rc = {r['id']: r for r in json.load(open(op))}
    except Exception as e:
        rc = {}
    for rec in res['variants']:
        r = rc.get(rec['id'])
        if r is None: continue
        rec['recheck'] = r
        rand = r.get('rand') or {}
        confirmed = [w for w in r.get('witness', []) if w.get('same') is False]
        rec['truth_diff'] = bool(confirmed) or (rand.get('diff', 0) > 0)
        s = rec.get('status')
        if s == 'equal':
            if rand.get('diff', 0) > 0: rec['final'] = 'FALSE-PROOF'
            elif r.get('error'): rec['final'] = 'UNKNOWN'
            else:
                rec['final'] = 'PROVEN' if (rec.get('domain') == 'all' and not rec.get('active_cuts')) else 'BOUNDED'
        elif s == 'diff':
            rec['final'] = 'REFUTED' if confirmed else 'UNKNOWN'
        else: rec['final'] = 'UNKNOWN'
for rec in res['variants']:
    rec.setdefault('final', 'UNKNOWN')
res['total_secs'] = round(time.time() - t_start, 1)
save()
