import lowprio, sys, json, time
from sem import *
import engine
from engine import run_function
from equiv import dyn_params, cut_conds
import p2eq
i=int(sys.argv[1])
D=json.load(open('data/terms.json')); f=D['funcs'][i]; prog=D['progs'][f['abs']]
P=json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/rs1/out/fnpairs.json')))[i]
params=dyn_params(len(f['fn']['params'])); engine.DEADLINE[0]=time.time()+100
RA=run_function(prog,f['fn'],params,bound=4); RB=run_function(prog,P['fnNew'],params,bound=4)
print('paths',len(RA['paths']),len(RB['paths']),'cuts',len(RA['cuts']),len(RB['cuts']))
G=p2eq.goals(RA,RB); print('goals',len(G))
for g,lab in G[:12]:
    t=time.time(); s=Solver(); s.set('timeout',10000); s.add(g); r=s.check(); print(lab,r,round(time.time()-t,2), len(str(g)))
# pc only
n=0
for ia,(pa,ka,sa) in enumerate(RA['paths'][:6]):
    for ib,(pb,kb,sb) in enumerate(RB['paths'][:6]):
        t=time.time(); s=Solver(); s.set('timeout',5000); s.add(*(pa+pb)); r=s.check(); print('pc',ia,ib,ka,kb,r,round(time.time()-t,2))
