"""handcheck.py RESULTS.jsonl[,..] N SEED : print N random solved items (source, program, 3 table rows) for reading by hand."""
import sys, os, json, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import aimed
def show(e):
    if not isinstance(e, list): return json.dumps(e)
    op = e[0]
    if op == 'var': return e[1]
    if op == 'lit': return json.dumps(e[1])
    if op == 'case': return 'case %s of ' % show(e[1]) + '; '.join('%s %s -> %s' % (m[:12], n, show(b)) for m, n, b in e[2])
    if op == 'rec': return '{' + ', '.join(f + ': ' + show(x) for f, x in e[1]) + '}'
    if op in ('map', 'filter'): return '%s(%s, %s => %s)' % (op, show(e[1]), e[2], show(e[3]))
    if op == 'fold': return 'fold(%s, %s, (%s,%s) => %s)' % (show(e[1]), show(e[2]), e[3], e[4], show(e[5]))
    if op == 'list': return '[' + ', '.join(show(x) for x in e[2:]) + ']'
    if op == 'get': return show(e[1]) + '.' + e[2]
    return op + '(' + ', '.join(show(x) for x in e[1:] if not (isinstance(x, str) and op == 'prim' and False)) + ')'
if __name__ == '__main__':
    rs = [json.loads(l) for fn in sys.argv[1].split(',') for l in open(fn, encoding='utf8')]
    rs = [r for r in rs if r['status'] == 'exact-checked' and not r.get('const')]
    random.Random(int(sys.argv[3])).shuffle(rs); real = {}
    for fn in ('train', 'held'):
        for l in open(os.path.dirname(HERE) + '/data/real0_%s.jsonl' % fn, encoding='utf8'):
            d = json.loads(l); real[d['id']] = d
    for r in rs[:int(sys.argv[2])]:
        d = real[r['id']]; src = aimed.source(d['repo'], d['file'], d['name']) or '(no source)'
        print('=' * 90); print(r['id'], '| how', r.get('how'), '| fresh', r.get('n_fresh'), 'real-failed', r.get('nfail_real'), '/', r.get('ntot'))
        print('SOURCE:', src[:int(os.environ.get("SRCN",450))].replace('\n', ' ')); print('PROGRAM:', show(r['expr']))
        for x in d['rows'][:3]: print('  row', json.dumps(x['in'])[:100], '->', json.dumps(x['out'])[:80])
