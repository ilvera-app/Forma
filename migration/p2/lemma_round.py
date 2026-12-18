import time
from sem import *
from rust2 import r_js_round
x = Const('x', F64)
for nm, a, b in (('round', js_round(x), r_js_round(x)),):
    s = Solver(); s.set('timeout', 120000); s.add(Not(nsame(a, b))); t = time.time(); print(nm, s.check(), round(time.time() - t, 1))
