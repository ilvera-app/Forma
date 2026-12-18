import json, sys
from sem import *
import engine
from engine import run_function
from equiv import dyn_params, check_equiv, pair_diff
import transform as T, random
i=int(sys.argv[1]); rule=sys.argv[2]
D=json.load(open('data/terms.json')); f=D['funcs'][i]; fnA=f['fn']
mv=T.enumerate_variants(fnA, T.MUT, 'mut', per_rule=1, seed=100+i); random.Random(i).shuffle(mv)
v=[m for m in mv[:4] if m['rule']==rule][0]
params=dyn_params(len(fnA['params']))
RA=run_function(D['progs'][f['abs']], fnA, params, bound=3); RB=run_function(D['progs'][f['abs']], v['fn'], params, bound=3)
print('A paths', len(RA['paths']), 'B paths', len(RB['paths']), 'cutsA', len(RA['cuts']), 'cutsB', len(RB['cuts']))
for pc,k,sn in RA['paths']: print('A', k, str(And(*pc))[:150] if pc else True, str(sn)[:100])
for pc,k,sn in RB['paths']: print('B', k, str(And(*pc))[:150] if pc else True, str(sn)[:100])
d=pair_diff(RA,RB); print('diff simplified false?', is_false(simplify(d)))
s=Solver(); s.add(d); print(s.check())
# pairwise
print('--- pairwise')
for a,(pa,ka,sa) in enumerate(RA['paths']):
    for b,(pb,kb,sb) in enumerate(RB['paths']):
        c=And(*(pa+pb)) if (pa or pb) else BoolVal(True)
        e=BoolVal(False) if ka!=kb else simplify(Not(__import__('engine').snap_eq(sa,sb)))
        s=Solver(); s.set('timeout',5000); s.add(c); r1=s.check()
        s2=Solver(); s2.set('timeout',5000); s2.add(c, e); r2=s2.check()
        print(a,b,ka,kb,'pc',r1,'pc&diff',r2, 'eq-false' if is_false(e) else '')
print('--- check_equiv')
r=check_equiv(RA,RB,params,timeout_ms=30000); print({k:v for k,v in r.items() if k!='witnesses'})
