"""before/after PROVEN count: e2e run11 node states + pr1 results (R1 judge + prove, line B prove). A function moves to PROVEN only if
typed replay is clean (n>=1, bad=0) AND the pr1 prover run says PROVEN AND its plant check has no PROVEN/BOUNDED mutant."""
import json, glob, collections, os
AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/')
N = json.load(open(AI + 'pr1/out/nodes.json'))
J = json.load(open(AI + 'pr1/out/judge_extra.json'))
P = {**json.load(open(AI + 'pr1/out/prove_R1.json')), **json.load(open(AI + 'pr1/out/prove_B.json'))}
PL = {}
for f in glob.glob(AI + 'pr1/pv4c/data/p2out/rust_plant_pr1_*.json'):
    PL[os.path.basename(f)[15:-5]] = collections.Counter(r['final'] for r in json.load(open(f)))
# planted mutants that came out PROVEN but are the SAME program (checked by reading the code):
# moonHourAngle and-first: unwrap_or(NAN) -> unwrap_or(1.0 + NAN) (still NaN); moonHeight sin-cos: changes azimuth(), whose field moonHeight never reads
EQUAL = {'moonHourAngle': 1, 'moonHeight': 1}
before = sum(n['level'] == 'PROVEN' for n in N); typed_b = sum(1 for n in N if (n['typed_replay'] or {}).get('state') == 'clean')
moved = []; rows = []
for n in N:
    k = n['lib'] + '/' + n['name']
    if k not in P: continue
    j = J.get(k); rep = (j['n'], j['bad']) if j else ((n['typed_replay'] or {}).get('n'), (n['typed_replay'] or {}).get('bad'))
    pl = PL.get(n['name']); eq = EQUAL.get(n['name'], 0)
    ok_pl = pl is not None and pl.get('PROVEN', 0) + pl.get('BOUNDED', 0) - eq == 0 and pl.get('REFUTED', 0) > 0
    new = P[k]['verdict'] == 'PROVEN' and rep[0] and rep[1] == 0 and ok_pl
    rows.append((k, n['level'], rep, P[k]['verdict'], (P[k].get('why') or '')[:60], dict(pl) if pl else None, 'PROVEN' if new else n['level']))
    if new: moved.append(k)
typed_a = typed_b + sum(1 for k, j in J.items() if j['n'] and not j['bad'])
print('| function | before | replay n/bad | prover | why | plants | after |'); print('|---|---|---|---|---|---|---|')
for r in rows: print('| ' + ' | '.join(str(x) for x in r) + ' |')
print(f'\nPROVEN before {before}, after {before + len(moved)} (+{len(moved)}); typed (replay clean) before {typed_b}, after {typed_a}')
