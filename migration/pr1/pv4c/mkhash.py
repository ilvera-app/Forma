"""PV4: add the text hash (rust_p2.fn_closure_hash) to every summary whose function is PROVEN in the PV3/PV4 tables; drop the others."""
import json, re, sys
sys.argv = ['x', 'one']
src = open('rust_p2.py', encoding='utf-8').read()
import importlib.util
from rust3 import parse3
import hashlib
def fn_closure_hash(fns, name):
    seen = []; todo = [name]
    while todo:
        n = todo.pop()
        if n in seen or n not in fns: continue
        seen.append(n); r = repr(fns[n])
        for m in fns:
            if m not in seen and re.search(r"'%s'" % re.escape(m), r): todo.append(m)
    return hashlib.sha256(''.join(n + repr(fns[n]) for n in sorted(seen)).encode()).hexdigest()[:20]
T = json.load(open('data/pv3_table.json')); proven = {(r['lib'], r['name']) for r in T if r['verdict'] == 'PROVEN'}
S = json.load(open('data/summaries.json')); out = {}; dropped = []
for lib, d in S.items():
    for n, s in d.items():
        if (lib, n) not in proven: dropped.append((lib, n)); continue
        text = open('rust/%s__%s.rs' % (lib, re.sub(r'\W', '_', n)), encoding='utf-8-sig').read()
        fns, consts, first = parse3(text)
        assert first == s['rust'], (lib, n, first, s['rust'])
        s['hash'] = fn_closure_hash(fns, first); out.setdefault(lib, {})[n] = s
json.dump(out, open('data/summaries.json', 'w')); print('kept', sum(len(v) for v in out.values()), 'dropped', dropped)
