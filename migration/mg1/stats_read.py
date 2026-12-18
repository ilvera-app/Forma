"""mg1/stats_read.py: READ-level numbers (P2 coverage, P3 good rows, P4 dependencies) for modes mg1 and ft1like. -> out/stats_read.json"""
import sys, os, json
LIB = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg1/lib'); sys.path.insert(0, LIB)
import realise2 as R2
from common import load_vocab
voc = load_vocab()
LIBS = ['string-similarity', 'fill-range', 'dequal', 'js-levenshtein', 'ini', 'parse-numeric-range']; FT1 = LIBS[:3]
res = {}
for mode in ('mg1', 'ft1like'):
    O = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg1/out/%s/') % mode; per = []; deps = []
    for L in LIBS:
        meta = json.load(open(O + 'meta_%s.json' % L)); items = {}
        p = O + 'items_%s.jsonl' % L
        if os.path.exists(p):
            for l in open(p, encoding='utf8'):
                d = json.loads(l); items[(d['file'], d['name'])] = d
        for m in meta['fns']:
            d = items.get((m['file'], m['name']))
            e = dict(lib=L, name=m['name'], file=m['file'], status=m['status'], usable=False, goodShare=0.0)
            if d is not None:
                pi = R2.prep_item(d, voc); e['usable'] = pi is not None
                good = sum(1 for r in d['rows'] if not (isinstance(r['out'], dict) and '$fail' in r['out'])); e['goodShare'] = round(good / len(d['rows']), 2); e['nrows'] = len(d['rows'])
                e['nusable'] = len(pi['rows']) if pi else 0
            e['nHang'] = m.get('nHang', 0); per.append(e)
        for dm in meta.get('deps', []): dm = dict(dm); dm['lib'] = L; deps.append(dm)
    n = len(per); n27 = [e for e in per if e['lib'] in FT1]
    res[mode] = dict(per=per, deps=deps, n_all=n, usable_all=sum(e['usable'] for e in per), usable_ft1=sum(e['usable'] for e in n27), n_ft1=len(n27),
                     good50_all=sum(1 for e in per if e['usable'] and e['goodShare'] >= 0.5), hangs=sum(e['nHang'] for e in per))
    print(mode, 'functions', n, 'usable', res[mode]['usable_all'], '| FT1 libs usable', res[mode]['usable_ft1'], 'of', len(n27), '| good>=50%:', res[mode]['good50_all'], 'of', n, '| hang calls', res[mode]['hangs'])
    for d in deps: print('   dep', d.get('module'), d.get('member'), d.get('status'), 'goodShare', d.get('goodShare'), 'rows', d.get('nRows'))
json.dump(res, open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/mg1/out/stats_read.json'), 'w'), indent=1)
