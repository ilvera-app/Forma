"""summ1.py RESULTS.jsonl[,..] : counts by status; solved = exact-checked, non-constant, re-runnable"""
import sys, json, collections
rs = [json.loads(l) for fn in sys.argv[1].split(',') for l in open(fn, encoding='utf8')]
C = collections.Counter(r['status'] for r in rs)
solved = [r for r in rs if r['status'] == 'exact-checked' and not r.get('const')]
print('items', len(rs), dict(C)); print('solved (exact, aimed, non-constant):', len(solved), ' constant-output exact:', sum(1 for r in rs if r['status'] == 'exact-checked' and r.get('const')))
print('how', collections.Counter(r.get('how') for r in solved)); print('rerunnable', sum(1 for r in rs if r.get('rerunnable')), 'job', collections.Counter(r.get('job') for r in rs))
print('table-only (not counted)', C['table-only'], 'refuted', C['refuted'], 'refuted after any rerun', sum(1 for r in rs if r['status'] == 'refuted'))
