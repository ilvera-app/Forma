import lowprio, json, sys, time, traceback
from sem import *
from engine import run_function, Unsupported
from equiv import dyn_params
D = json.load(open('data/terms.json'))
i = int(sys.argv[1]); bound = int(sys.argv[2]) if len(sys.argv) > 2 else 3
f = D['funcs'][i]; t0 = time.time()
try:
    R = run_function(D['progs'][f['abs']], f['fn'], dyn_params(len(f['fn']['params'])), bound=bound)
    r = {'st': 'ok', 'why': '%d paths, %d cuts' % (len(R['paths']), len(R['cuts']))}
except Unsupported as e: r = {'st': 'unsup', 'why': str(e)}
except RecursionError: r = {'st': 'err', 'why': 'recursion'}
except Exception as e: r = {'st': 'err', 'why': traceback.format_exc().splitlines()[-1][:160]}
r.update(i=i, lib=f['lib'], name=f['name'], secs=round(time.time() - t0, 1))
print(json.dumps(r), flush=True)
