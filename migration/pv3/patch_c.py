t = open('rust_p2.py', encoding='utf-8').read()


def rep(old, new):
    global t
    assert old in t, old[:70]
    t = t.replace(old, new, 1)


# 1. summary registry helpers (before prove_one)
rep("def prove_one(row, idx, text, exe, rec, nrand=300):", '''SUMM_PATH = 'data/summaries.json'


def snake_name(n):
    r = re.sub(r'[^\\w]', '_', n); r = re.sub(r'([a-z0-9])([A-Z])', lambda m: m.group(1) + '_' + m.group(2), r).lower()
    return ('_' + r) if r[:1].isdigit() else r


def load_summaries(lib):
    try: d = json.load(open(SUMM_PATH))
    except Exception: return {}
    def tup(x):
        return tuple(tup(y) for y in x) if isinstance(x, list) else x
    return {n: dict(s, shape=tup(s['shape'])) for n, s in d.get(lib, {}).items()}


def save_summary(lib, name, spec):
    try: d = json.load(open(SUMM_PATH))
    except Exception: d = {}
    d.setdefault(lib, {})[name] = spec
    json.dump(d, open(SUMM_PATH, 'w'))


def prove_one(row, idx, text, exe, rec, nrand=300):''')
# 2. activate summaries for this function (callees of the same library that are PROVEN)
rep("    PARSED = parse3(text)\n    RA = {'paths': [], 'cuts': [], 'steps': 0}", '''    PARSED = parse3(text)
    engine.SUMM_JS.clear(); engine.SUMM_RS.clear(); del engine.SUMM_USED[:]
    if os.environ.get('SUMM') == '1':
        sm = load_summaries(row['lib'])
        for jsn, spec in sm.items():
            if jsn != row['name'] and spec['rust'] in PARSED[0] and spec['rust'] != PARSED[2]:
                engine.SUMM_JS[jsn] = spec; engine.SUMM_RS[spec['rust']] = spec
    RA = {'paths': [], 'cuts': [], 'steps': 0}''')
# 3. after the verdict: store a summary for proven pure functions
rep("    unb = (rec.get('domain') == 'all' and not rec.get('active_cuts'))\n    bnd", '''    rec['summ_used'] = list(engine.SUMM_USED)
    unb = (rec.get('domain') == 'all' and not rec.get('active_cuts'))
    bnd''')
rep("    return rec\n\n\ndef compile_rs", '''    if rec['final'] == 'PROVEN' and all(isinstance(x, str) and x in ('num', 'str', 'bool') for x in tt) and all(k == 'ret' for _, k, _ in RA['paths'] + RB['paths']):
        shapes = [engine.shape_of(s) for _, _, s in RA['paths']]
        if shapes and all(s is not None and s == shapes[0] for s in shapes):
            save_summary(row['lib'], row['name'], {'rust': PARSED[2], 'args': list(tt), 'shape': shapes[0], 'uf': 'sum_%s_%s' % (row['lib'], PARSED[2])})
    return rec


def compile_rs''')
open('rust_p2.py', 'w', encoding='utf-8').write(t)
