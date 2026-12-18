import json, sys
sys.path.insert(0, '.')
from moves import *
n = agree = cant = 0; bad = []
for l in open(sys.argv[1]):
    r = json.loads(l); n += 1
    if 'cant' in r: cant += 1; bad.append((r['seed'], r['cant'], r['src'])); continue
    if same_obj(r['obj'], r['expect']): agree += 1
    else: bad.append((r['seed'], 'DIFF', r['src']))
print('total', n, 'lifter agrees with generator', agree, 'lifter said cant', cant, 'other', len(bad) - cant)
for b in bad[:6]: print(b[0], b[1]); print(b[2]); print('--')
