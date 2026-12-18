"""summ2.py: tables for the report from runs/*.pt.json. usage: python summ2.py"""
import json, os, glob
R = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/gpu2/runs/')
def get(n):
    f = R + n + '.pt.json'
    return json.load(open(f))['final'] if os.path.exists(f) else None
def row(n):
    d = get(n)
    if not d: return None
    h = d['held']; return d, h
print('## scaling grid (held-out token loss, nats/step; acc in brackets)')
print('| model | params | D1 | D2 | D3 |'); print('|---|---|---|---|---|')
for m, nm in [('m1', 'm1 H128 L2'), ('m2', 'm2 H256 L3'), ('m3', 'm3 H512 L3')]:
    cells = []; par = ''
    for D in ['D1', 'D2', 'D3']:
        r = row('g_%s_%s' % (m, D))
        if r: cells.append('%.3f (%.3f)' % (r[1]['loss'], r[1]['acc'])); par = r[0]['params']
        else: cells.append('-')
    print('| %s | %s | %s |' % (nm, par, ' | '.join(cells)))
print('\n## by size bucket (D3)')
print('| model | <=4 | 5-7 | 8-12 | 13-20 |'); print('|---|---|---|---|---|')
for m in ['m1', 'm2', 'm3']:
    r = row('g_%s_D3' % m)
    if r: print('| %s | %s |' % (m, ' | '.join('%.3f' % r[1]['loss_b%d' % b] for b in range(4))))
print('\n## other runs')
for n in ['ctl_m2_realonly', 'rc_m2', 'g_m3_distill', 'fo_m2_D1', 'fo_m2_D2', 'fo_m2_D3'] + [os.path.basename(f)[:-8] for f in sorted(glob.glob(R + 'cz_*.pt.json'))]:
    r = row(n)
    if r: print('%-22s loss %.3f acc %.3f items %d params %d steps %d secs %d  buckets %s' % (n, r[1]['loss'], r[1]['acc'], r[0]['items'], r[0]['params'], r[0]['steps'], r[0]['train_secs'], [round(r[1]['loss_b%d' % b], 3) for b in range(4)]))
