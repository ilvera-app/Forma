"""usage: python p2run.py I [bound=4] [budget=240] [nmut=8] [nunsafe=4]
Function I: A = lifted original (LW1 term). B = (rs) the rs1 restructured version, (mut) planted bugs, (unsafe) plausible-but-wrong rewrites.
Symbolic run + z3 per-path goals, then EVERY verdict is re-run in node. Writes data/p2out/<I>.json"""
import lowprio, sys, json, time, subprocess, os, traceback, random
from sem import *
import engine
from engine import run_function, Unsupported
from equiv import dyn_params
from p2eq import check_equiv2
import transform as T
from modelcheck import check_cases

i = int(sys.argv[1]); bound = int(sys.argv[2]) if len(sys.argv) > 2 else 4
budget = float(sys.argv[3]) if len(sys.argv) > 3 else 240
nmut = int(sys.argv[4]) if len(sys.argv) > 4 else 8
nuns = int(sys.argv[5]) if len(sys.argv) > 5 else 4
t_start = time.time(); engine.DEADLINE[0] = t_start + budget
D = json.load(open('data/terms.json')); f = D['funcs'][i]; prog = D['progs'][f['abs']]; fnA = f['fn']
PAIRS = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/rs1/out/fnpairs.json'), encoding='utf-8'))
os.makedirs('data/p2out', exist_ok=True)
outp = 'data/p2out/%d.json' % i
res = {'i': i, 'lib': f['lib'], 'name': f['name'], 'bound': bound, 'variants': []}
params = dyn_params(len(fnA['params']))


def save(): json.dump(res, open(outp, 'w'))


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
variants = []
p = PAIRS[i]
res['rs_changed'] = bool(p['changed'])
if p['changed']: variants.append({'kind': 'rs', 'rule': 'rs1-restructure', 'site': 0, 'fn': p['fnNew']})
fnS = T.simplify_fn(fnA)
if fnS != fnA and fnS != p.get('fnNew'): variants.append({'kind': 'simp', 'rule': 'simplify', 'site': 0, 'fn': fnS})
mv = T.enumerate_variants(fnA, T.MUT, 'mut', per_rule=1, seed=100 + i); random.Random(i).shuffle(mv); variants += mv[:nmut]
uv = T.enumerate_variants(fnA, T.UNSAFE, 'unsafe', per_rule=1, seed=i); random.Random(i + 1).shuffle(uv); variants += uv[:nuns]
jobs = []
for vi, v in enumerate(variants):
    rec = {'kind': v['kind'], 'rule': v['rule'], 'site': v['site'], 'id': '%d_%d' % (i, vi)}
    if time.time() > engine.DEADLINE[0]:
        rec['status'] = 'unknown'; rec['why'] = 'time budget'; res['variants'].append(rec); continue
    t0 = time.time()
    try:
        engine.DEADLINE[0] = max(engine.DEADLINE[0], time.time() + 20)
        RB = run_function(prog, v['fn'], params, bound=bound)
        eq = check_equiv2(RA, RB, params)
        rec.update(eq); rec['pathsB'] = len(RB['paths'])
    except Unsupported as e:
        rec['status'] = 'unknown'; rec['why'] = 'unsupported in B: ' + str(e)
    except Exception as e:
        rec['status'] = 'unknown'; rec['why'] = 'error: ' + traceback.format_exc().splitlines()[-1][:160]
    rec['secs_check'] = round(time.time() - t0, 1)
    res['variants'].append(rec)
    prim_only = rec.get('status') == 'equal' and rec.get('domain') == 'prim'
    jobs.append({'id': rec['id'], 'i': i, 'fnB': v['fn'], 'witnesses': rec.get('witnesses', []), 'nrand': 400 if v['kind'] in ('rs', 'simp') else 1500, 'primOnly': False})
    save()
if jobs:
    jp = 'data/p2out/jobs_%d.json' % i; op = 'data/p2out/rc_%d.json' % i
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
        rec['counterexample'] = (confirmed[0] if confirmed else (rand.get('ex') if rand.get('diff', 0) > 0 else None))
        s = rec.get('status'); unb = (rec.get('domain') == 'all' and not rec.get('active_cuts'))
        if r.get('error'): rec['final'] = 'UNKNOWN'; rec['why'] = rec.get('why') or 'node re-check error'
        elif rec['truth_diff']:
            if s == 'equal' and unb: rec['final'] = 'FALSE-PROOF'
            else: rec['final'] = 'REFUTED'; rec['escape'] = (s == 'equal')   # equal inside the stated bound, real difference outside it
        elif s == 'equal': rec['final'] = 'PROVEN' if unb else 'BOUNDED'
        elif s == 'diff' and rec.get('obj_only') and rec.get('prim_equal'): rec['final'] = 'BOUNDED'; rec['domain'] = 'prim'
        else: rec['final'] = 'UNKNOWN'
for rec in res['variants']: rec.setdefault('final', 'UNKNOWN')
res['total_secs'] = round(time.time() - t_start, 1)
save()
