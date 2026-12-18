import json, sys, time, faulthandler
faulthandler.dump_traceback_later(100, exit=True)
from sem import *
from engine import run_function, Unsupported
from equiv import dyn_params
D = json.load(open('data/terms.json'))
f = D['funcs'][int(sys.argv[1])]
print(f['lib'], f['name'], json.dumps(f['fn'])[:600])
R = run_function(D['progs'][f['abs']], f['fn'], dyn_params(len(f['fn']['params'])), bound=4)
print(len(R['paths']), len(R['cuts']))
