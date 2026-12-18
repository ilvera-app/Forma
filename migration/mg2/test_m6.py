"""M6: the aimed OBJECT-FIELD check must refute the wrong MG1 program for fill-range stringify (and accept the right one)."""
import sys, os, json
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg2/lib')); os.environ.setdefault('W2_VOCAB', (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/w2/data/vocab/vocab_w2.json'))
import realise2 as R2, aimed
from sorts import *
from srv import Srv
srv = Srv()
d = [json.loads(l) for l in open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg2/out/mg2/items_fill-range.jsonl'), encoding='utf8')]
d = [x for x in d if x['name'] == 'stringify'][0]
job = dict(repo=d['repo'], file=d['file'], name=d['name'], sorts=[t for _, t in d['scope']], consts=[]); job['sorts_exact'] = [R2.widen(t) for t in job['sorts']]
names = [n for n, _ in d['scope']]; ks = [sk(t) for _, t in d['scope']]
src = aimed.source(job['repo'], job['file'], job['name']); of = aimed.objfield(ks, [x['in'] for x in d['rows']], src)
print('scope', d['scope'], 'objfield inputs', len(of), 'fields', aimed.fields_of(src))
wrong = ['or', ['typeis', 'str', ['var', 'p1']], ['typeis', 'str', ['var', 'p0']]]
right = ['or', ['or', ['typeis', 'str', ['var', 'p0']], ['typeis', 'str', ['var', 'p1']]], ['eq', ['oget', ['var', 'p2'], ['lit', 'stringify']], ['lit', True]]]
for nm, e in (('wrong (MG1 program)', wrong), ('right', right)):
    for label, extra in (('WITHOUT object-field inputs', []), ('WITH object-field inputs', of)):
        r = srv.call('exact', repo=job['repo'], file=job['file'], name=job['name'], sorts=job['sorts_exact'], consts=[], names=names, cands=[e], seeds=[880011, 880012], n=250, inputs=extra)
        x = r['res'][0]; print(nm, label, 'bad', x['bad'], 'of', x['n'], 'first bad', json.dumps(x['firstBad'])[:160] if x['firstBad'] else None)
srv.close()
