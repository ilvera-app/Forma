"""mg1/interp_check.py: fresh cases (real JS) vs the program run by the checker's evaluator (used for functions the Rust printer cannot print: sort 'obj'). -> out/rust/program_vs_js_interp.json"""
import json,sys,os
sys.path.insert(0,(__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg1/lib'))
from srv import Srv
A=(__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg1/out/rust/')
P=json.load(open(A+'progs_fill-range.json'))['progs']; C=json.load(open(A+'cases_fill-range.json'))
srv=Srv(); keep=[]; nop=[]; res={}
for p in P:
    names=[n for n,_ in p['scope']]; cs=C[p['name']]
    r=srv.call('eval', cand=p['expr'], names=names, rows=[c['in'] for c in cs])
    bad=0; first=None
    for c,o in zip(cs,r['outs']):
        pf = o is None or (isinstance(o['v'], dict) and '$fail' in o['v'])
        ok = pf if c.get('fail') else (not pf and json.dumps(o['v'],sort_keys=True)==json.dumps(c['out'],sort_keys=True))
        if not ok:
            bad+=1
            if first is None: first=dict(inp=c['in'], real=c.get('out','FAIL'), prog=o)
    res[p['name']]=dict(cases=len(cs), mismatches=bad, first=first); print(p['name'], len(cs), 'mismatch', bad, json.dumps(first)[:200])
    if any('obj' in json.dumps(k) for _,k in p['scope']) or p['out']=='obj': nop.append(p['name'])
    else: keep.append(p)
json.dump(res, open(A+'program_vs_js_interp.json','w'), indent=1); json.dump(dict(progs=keep), open(A+'progs_fill-range.json','w'), indent=1); json.dump(nop, open(A+'no_printer.json','w'))
json.dump({k:v for k,v in C.items() if k in [p['name'] for p in keep]}, open(A+'cases_fill-range.json','w')); print('printable', [p['name'] for p in keep], 'obj:', nop); srv.close()
