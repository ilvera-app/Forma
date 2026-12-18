import json, sys, time, collections, traceback
from sem import *
from engine import run_function, Unsupported
from equiv import dyn_params
D = json.load(open('data/terms.json'))
res = collections.Counter(); rows = []
for f in D['funcs']:
    prog = D['progs'][f['abs']]; fn = f['fn']
    t0 = time.time()
    try:
        R = run_function(prog, fn, dyn_params(len(fn['params'])), bound=4)
        st = 'ok'; why = '%d paths, %d cuts' % (len(R['paths']), len(R['cuts']))
    except Unsupported as e:
        st = 'unsup'; why = str(e)
    except RecursionError as e:
        st = 'err'; why = 'recursion'
    except Exception as e:
        st = 'err'; why = traceback.format_exc().splitlines()[-1][:150]
    res[st] += 1
    rows.append((f['lib'], f['name'], st, why, round(time.time() - t0, 1)))
    print(f['lib'], f['name'], st, why, round(time.time() - t0, 1), flush=True)
print(res)
c = collections.Counter(r[3].split(':')[0] if r[2] != 'ok' else '' for r in rows)
print(c.most_common(40))
