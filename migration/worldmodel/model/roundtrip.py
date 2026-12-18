import json, sys
sys.path.insert(0, '.')
from moves import *
rows = json.load(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/slice/lifted.json')))
ok = [r for r in rows if 'obj' in r]
bad = 0; n = 0; sizes = []
for r in ok:
    t = r['obj']['body']; pt = ['n' if x == 'num' else 'b' for x in r['obj']['ptypes']]
    ms = obj_to_moves(t)
    t2 = moves_to_obj(ms, pt, 'n' if t['t'] == 'num' else 'b')
    n += 1; sizes.append(len(ms))
    if not same_obj(t, t2): bad += 1
    # every move in the sequence was legal (moves_to_obj replays the legality machine and raises otherwise)
print('objects', n, 'round trip failures', bad, 'moves per function: min', min(sizes), 'max', max(sizes), 'avg %.1f' % (sum(sizes) / n))
# illegal moves are refused
b = Builder('n', ['n', 'b'])
for name, why in [('TRUE', 'bool in a number hole'), ('P1', 'bool parameter in a number hole'), ('P5', 'parameter that does not exist'), ('LT', 'comparison in a number hole')]:
    try: b.apply(name); print('NOT REFUSED', name)
    except ValueError: print('refused:', why)
b.apply('ADD'); 
try: b.apply('ITEB'); print('NOT REFUSED ITEB')
except ValueError: print('refused: choice of true/false in a number hole')
