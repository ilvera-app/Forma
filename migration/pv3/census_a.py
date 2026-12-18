"""count what the symbolic executor supports now: usage python census_a.py START STEP OUTFILE [secs]"""
import lowprio, sys, json, time, traceback, os
import engine
from engine import run_function, Unsupported
from equiv import dyn_params
D=json.load(open('data/terms.json'))
start,step,outp=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; secs=float(sys.argv[4]) if len(sys.argv)>4 else 45
done=set()
if os.path.exists(outp):
    for l in open(outp): done.add(json.loads(l)['i'])
for i in range(start,len(D['funcs']),step):
    if i in done: continue
    f=D['funcs'][i]; t=time.time(); engine.DEADLINE[0]=t+secs; rec={'i':i,'lib':f['lib'],'name':f['name']}
    try:
        R=run_function(D['progs'][f['abs']], f['fn'], dyn_params(len(f['fn']['params'])), bound=4)
        rec.update(A='ok',paths=len(R['paths']),cuts=len(R['cuts']))
    except Unsupported as e: rec.update(A='unsupported',why=str(e))
    except Exception: rec.update(A='error',why=traceback.format_exc().splitlines()[-1][:150])
    rec['secs']=round(time.time()-t,1)
    open(outp,'a').write(json.dumps(rec)+'\n')
