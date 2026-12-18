"""pr1 census: for every not-PROVEN function of e2e run11 (e2e/out/*/graph.json), the stage where it was lost and why."""
import json, glob, re, csv, collections
AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/')
rows = []
for f in sorted(glob.glob(AI + 'e2e/out/*/graph.json')):
    g = json.load(open(f, encoding='utf8'))
    rows += [n for n in g.values() if n['kind'] == 'fn']
assert len(rows) == 181

TYPED_BUCKETS = [
    (r'type clash|number expected', 'T1 one value has two types (string-or-array, number-or-string, date-or-number)'),
    (r'type not determined|on an undetermined type|index of Option|\.length of num', 'T2 type cannot be fixed (any-typed input, Option index)'),
    (r'recursive type', 'T3 recursive type (diff tuples / nested arrays)'),
    (r'module value .* not a printable constant', 'T4 uses a built-in global object (Array, Object, Date, RegExp, Error, Buffer, String, semver)'),
    (r'function used as a value|call of a local value|callback', 'T5 functions as values / callbacks'),
    (r'call of unknown function', 'T6 calls a function that has no typed form'),
    (r'forin|assignment to a member|field assignment|push on a temporary|outer variable|splice|destructuring', 'T7 mutation of objects / arrays, for-in, destructuring'),
    (r'regex|exec|string method|match array', 'T8 regex / string method not in the typed step'),
    (r'expression new|opt-chain|concat|toString|void|codePointAt', 'T9 other JS feature (new, ?., concat, toString, void)'),
]


def bucket(n):
    t = n['typed'] or {}; st = t.get('status'); why = t.get('why') or ''
    tr = n['typed_replay'] or {}; p = n['proof'] or {}
    dyn = (n['dyn_replay'] or {}).get('state')
    if st == 'absent':
        return 'typing', 'T0 calls a dependency package (new Bn / new Pipe)', (n['dyn'] or {}).get('why') or why, f"t4 results: 'expression new'; translator: {(n['dyn'] or {}).get('why')}"
    if st == 'none':
        for rx, b in TYPED_BUCKETS:
            if re.search(rx, why):
                return 'typing', b, why, f't4 printer: "{why}"; translator replay={dyn}'
        if why == 'TYPED-MISMATCH':
            return 'typing', 'T10 typed Rust self-check differs from node in the last float bit', why, 't4 results mismatches: X 3ff0903d8f1a0704 (rust) vs ...0705 (node)'
        return 'typing', 'T? other', why, why
    if st == 'candidate' and tr.get('state') == 'no-cases':
        return 'typed replay', 'R1 no recorded case fits the typed domain (recorder never made a Date / full-arity numeric input)', 'n=0', f"t4 judge: n=0, all {tr.get('skipped')} recorded cases 'outside typed domain (arg types)'; types {t['types']}"
    if st == 'candidate' and tr.get('state') == 'clean':
        v = p.get('verdict'); w = p.get('why') or ''
        if v == 'BOUNDED':
            return 'prover', 'P5 BOUNDED only (loop bound 4)', 'BOUNDED', p.get('bounds') or ''
        if 'does not compile' in w:
            return 'prover', 'P1 glue: prover compiles against the OLD t3 runtime (t4 helpers s_to_lower, dict_get, re_replace_fn, uri_decode_component, f_not_lt missing)', w, 'rustc: cannot find function (t4 helper) in rtlib of t3'
        cut = w.startswith('unsupported: type ') and w[len('unsupported: type '):] not in t['types'] + [t['ret']]
        if 'IndexError' in w or 'RecursionError' in w or cut:
            return 'prover', 'P2 glue: e2e calls the prover wrong (types split on "," inside records; no big stack -> RecursionError)', w, f'types {t["types"]}; pv4 itself ran with big.py (big stack)'
        if 'timeout' in w or 'time limit' in w:
            return 'prover', 'P3 solver / time limit', w, w
        if 'unsupported' in w:
            return 'prover', 'P4 prover does not model a construct/type (Uni, Nul<Vec<Tup>>, split)', w, w
        return 'prover', 'P6 no reason recorded', w or 'UNKNOWN (why=None)', 'pv4 table: no reason recorded either'
    return '?', '?', '', json.dumps(t)[:100]


out = []
for n in rows:
    if n['level'] == 'PROVEN':
        continue
    stage, b, detail, ev = bucket(n)
    out.append(dict(function=f"{n['lib']}/{n['fn']}", level=n['level'], stage_lost=stage, bucket=b, reason=detail, evidence=ev))
with open(AI + 'pr1/out/census.csv', 'w', newline='', encoding='utf8') as fh:
    w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
c = collections.defaultdict(list)
for r in out:
    c[r['bucket']].append(r['function'])
lines = ['| stage | bucket | count | examples |', '|---|---|---|---|']
for b, fs in sorted(c.items(), key=lambda kv: -len(kv[1])):
    st = next(r['stage_lost'] for r in out if r['bucket'] == b)
    lines.append(f'| {st} | {b} | {len(fs)} | {fs[0]}; {fs[1] if len(fs) > 1 else ""} |')
st = collections.Counter(r['stage_lost'] for r in out)
lines += ['', 'by stage: ' + ', '.join(f'{k} {v}' for k, v in st.items()) + f'; total {len(out)}']
open(AI + 'pr1/out/buckets.md', 'w', encoding='utf8').write('\n'.join(lines) + '\n')
print('\n'.join(lines))
