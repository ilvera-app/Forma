import lowprio, sys, json, time, traceback
import engine
from engine import run_function, Unsupported
from equiv import dyn_params
D=json.load(open('data/terms.json'))
for a in sys.argv[1:]:
    i=int(a); f=D['funcs'][i]; engine.DEADLINE[0]=time.time()+60
    t=time.time()
    try:
        R=run_function(D['progs'][f['abs']], f['fn'], dyn_params(len(f['fn']['params'])), bound=3)
        print(i,f['name'],'ok',len(R['paths']),len(R['cuts']),round(time.time()-t,1))
    except Unsupported as e: print(i,f['name'],'UNS',e)
    except Exception: traceback.print_exc()
