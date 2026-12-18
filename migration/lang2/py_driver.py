"""PY_DRIVER (lang2, for py_check.js): run printed Python (or the Python evaluator in moves.py) on input lines.
   python py_driver.py ROWS.json MODULE.py|--eval < inputs     input line: "<id> <hex double or 0/1> ..."   output: 16 hex digits, NaN, t or f"""
import sys, json, struct, importlib.util, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moves
from pyprint import dec_num
rows = {r['id']: r for r in dec_num(json.load(open(sys.argv[1], encoding='utf8')))}
def floats(t):    # JSON gives whole-number literals as Python int; JavaScript numbers are doubles
    if t.get('k') == 'num': t['v'] = float(t['v'])
    for k in ('a', 'b', 'c'):
        if isinstance(t.get(k), dict): floats(t[k])
if sys.argv[2] == '--eval':
    for r in rows.values(): floats(r['obj'])
    call = lambda r, a: moves.evaluate(r['obj'], a)
else:
    spec = importlib.util.spec_from_file_location('printed', sys.argv[2]); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    fn = {i: getattr(mod, 'f%d' % i) for i in rows}
    call = lambda r, a: fn[r['id']](*a)
out = []
for line in sys.stdin:
    p = line.split()
    if not p: continue
    r = rows[int(p[0])]
    a = [(p[j + 1] == '1') if t == 'bool' else struct.unpack('>d', bytes.fromhex(p[j + 1]))[0] for j, t in enumerate(r['ptypes'])]
    v = call(r, a)
    if r['ret'] == 'bool':
        if not isinstance(v, bool): raise TypeError('f%d returned %r, not a boolean' % (r['id'], v))
        out.append('t' if v else 'f')
    else:
        if not isinstance(v, float): raise TypeError('f%d returned %r (%s), not a float' % (r['id'], v, type(v).__name__))
        out.append('NaN' if v != v else struct.pack('>d', v).hex())
sys.stdout.write('\n'.join(out) + '\n')
