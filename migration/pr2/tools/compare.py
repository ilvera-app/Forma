"""run11 (e2e/out_before_pr2) vs run12 (e2e/out): per-function level changes. usage: python compare.py [OUT_JSON]"""
import json, glob, os, sys, collections
E = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/')


def load(d):
    r = {}
    for p in glob.glob(E + d + '/*/graph.json'):
        for k, n in json.load(open(p, encoding='utf8')).items():
            if n.get('kind') == 'fn':
                r[k] = n
    return r


A, B = load(sys.argv[2] if len(sys.argv) > 2 else 'out_before_pr2'), load('out')
ca, cb = collections.Counter(n['level'] for n in A.values()), collections.Counter(n['level'] for n in B.values())
print('levels run11', dict(ca)); print('levels run12', dict(cb))
ta = sum(1 for n in A.values() if (n.get('typed_replay') or {}).get('state') == 'clean'); tb = sum(1 for n in B.values() if (n.get('typed_replay') or {}).get('state') == 'clean')
print('typed clean', ta, '->', tb)
ch = []
for k in sorted(set(A) | set(B)):
    a, b = A.get(k, {}), B.get(k, {})
    if a.get('level') != b.get('level') or (a.get('proof') or {}).get('verdict') != (b.get('proof') or {}).get('verdict'):
        ch.append(dict(fn=k, before=a.get('level'), after=b.get('level'), proof_before=(a.get('proof') or {}).get('verdict'), proof_after=(b.get('proof') or {}).get('verdict'),
                       why_after=((b.get('proof') or {}).get('why') or '')[:90], replay_after=[(b.get('typed_replay') or {}).get(x) for x in ('n', 'bad', 'state')]))
for c in ch:
    print(c)
if len(sys.argv) > 1:
    json.dump(ch, open(sys.argv[1], 'w'), indent=1)
