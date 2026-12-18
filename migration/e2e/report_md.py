"""MIGRATION_REPORT.md writer (the AI's `report` skill) and the one-row summary used by SUMMARY.md"""
import json, os, collections, re

AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/')
E2E = AI + 'e2e/'


def intent(lib):
    return json.load(open(AI + 'in1/intent/' + lib + '.json', encoding='utf8'))


def bug_split(lib):
    b = intent(lib)['bugs']
    real = [x for x in b if str(x['verdict']).upper().startswith('REAL')]
    return real, [x for x in b if 'DESIGN' in str(x['verdict']).upper()], [x for x in b if 'FALSE' in str(x['verdict']).upper()]


def summary_row(G, lib):
    ns = G.fn_nodes(lib)
    N = len(ns)
    exact = sum(1 for n in ns if n['dyn_replay'] and n['dyn_replay']['state'] == 'clean')
    typed = sum(1 for n in ns if n['typed_replay'] and n['typed_replay']['state'] == 'clean')
    proven = sum(1 for n in ns if n['form'] == 'typed' and n['level'] == 'PROVEN')
    bounded = sum(1 for n in ns if n['form'] == 'typed' and n['level'] == 'BOUNDED')
    gate = sum(1 for n in ns if n['gate'] and n['gate'].get('passed'))
    real, design, fa = bug_split(lib)
    lv = collections.Counter(n['level'] or 'NONE' for n in ns)
    L = G.lib_node(lib)
    return dict(lib=lib, functions=N, exact=exact, typed=typed, proven=proven, bounded=bounded, gate_pass=gate, bugs_real=len(real), bugs_design=len(design),
                bugs_false_alarm=len(fa), levels=dict(lv), exposed_typed=sum(1 for n in ns if n['form'] == 'typed'), exposed_dynamic=sum(1 for n in ns if n['form'] == 'dynamic'),
                not_migrated=sum(1 for n in ns if n['form'] in ('none', None)), refuted=sum(1 for n in ns if n['level'] == 'REFUTED'),
                crate_builds=L.get('built_ok'), fmt_clean=L.get('fmt_clean'), tests=L.get('test_result') and {k: L['test_result'][k] for k in ('passed', 'failed')},
                decisions=getattr(G, 'ndec', 0), seconds=round(getattr(G, 'seconds', 0)),
                engines=dict(typed=_eng('TYPED'), translator=_eng('TRANS'), prover=_eng('PROVER')))


def _eng(k):
    import mind
    return getattr(mind, k)


def write(G, lib):
    import mind
    ns = G.fn_nodes(lib)
    row = summary_row(G, lib)
    L = G.lib_node(lib)
    meta = mind.LIBMETA[lib]
    I = intent(lib)
    real, design, fa = bug_split(lib)
    o = []
    o.append(f'# MIGRATION REPORT: {lib} {meta["version"]} (JavaScript to Rust)')
    o.append('')
    o.append('Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.')
    o.append('')
    o.append('## In short')
    o.append(f'- Functions found: {row["functions"]}.')
    o.append(f'- Translator form (dynamic Rust, exact copy of JS behaviour): {row["exact"]} of {row["functions"]} match the real library on every recorded case.')
    o.append(f'- Typed form (plain Rust types): {row["typed"]} of {row["functions"]} match on every recorded case.')
    o.append(f'- Proven for all inputs (PROVEN): {row["proven"]}. Proven only inside bounds (BOUNDED): {row["bounded"]}. Everything else with a form is only TESTED.')
    o.append(f'- Gate (fmt + clippy + replay + anti-cheat rules): {row["gate_pass"]} of {row["functions"]} pass. A function that fails any rule is not a pass.')
    o.append(f'- Not migrated: {row["not_migrated"]}. Refuted by a real input: {row["refuted"]}.')
    o.append(f'- Suspected bugs in the ORIGINAL: {row["bugs_real"]} real, {row["bugs_design"]} design choices, {row["bugs_false_alarm"]} false alarms. Nothing was fixed; the owner decides.')
    o.append(f'- Crate builds: {row["crate_builds"]}. rustfmt clean: {row["fmt_clean"]}. Recorded-case tests: {row["tests"]}.')
    o.append(f'- Engines used: typed printer from `{row["engines"]["typed"]}`, translator from `{row["engines"]["translator"]}`, prover from `{row["engines"]["prover"]}`.')
    o.append('')
    o.append('## Level words')
    o.append('PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.')
    o.append('')
    o.append('## Every function')
    o.append('')
    o.append('| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |')
    o.append('|---|---|---|---|---|---|---|---|---|')
    for n in ns:
        def rp(r):
            return '-' if not r else f"{r['state']} {r['n'] - r['bad']}/{r['n']}"
        pr = (n['proof'] or {}).get('verdict', '-')
        g = n['gate']
        gs = 'PASS' if g and g.get('passed') else ('fail ' + ','.join(k for k, v in (g.get('rules') or {}).items() if not v.get('ok')) if g and g.get('rules') else ('-' if not g else 'fail'))
        o.append(f"| {n['name']} | {n['module']} | {n['form']} | {n['level']} | {rp(n['dyn_replay'])} | {rp(n['typed_replay'])} | {pr} | {'ok' if n['clippy'] else ('warn' if n['clippy'] is False else '-')} | {gs} |")
    o.append('')
    o.append('## The two scores')
    o.append(f'- Score 1, translator: {row["exact"]} of {row["functions"]}.')
    o.append(f'- Score 2, typed Rust: {row["typed"]} of {row["functions"]}.')
    o.append('- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.')
    o.append('')
    o.append('## Suspected bugs in the original library (kept as they are; waiting for the owner)')
    if not I['bugs']:
        o.append('- none found by the intent checks.')
    for b in I['bugs']:
        o.append(f"- [{b['verdict']}] `{b['function']}` ({b['fact']}): input `{b['input'][:200]}`")
        o.append(f"  - original gives: `{str(b['original_output'])[:200]}`")
        o.append(f"  - why this is unintended: {b['why_unintended']}")
        o.append(f"  - proposed fix (NOT applied): {b.get('proposed_fix') or 'none proposed'}")
        o.append('  - decision: waiting for the owner')
    o.append('')
    o.append('## What could not be migrated, and why')
    bad = [n for n in ns if n['form'] in ('none', None)]
    if not bad:
        o.append('- every function has a Rust form.')
    for n in bad:
        o.append(f"- `{n['name']}`: {mind.why_not(n)}")
    dynonly = [n for n in ns if n['form'] == 'dynamic']
    if dynonly:
        o.append('')
        o.append(f'Functions only in the dynamic (translator) form, why no typed form: ')
        for n in dynonly[:60]:
            t = n['typed'] or {}
            r = n['typed_replay']
            o.append(f"- `{n['name']}`: {t.get('why') or (('typed replay ' + r['state']) if r else t.get('status'))}")
    o.append('')
    o.append('## Counterexamples found by replay (real inputs)')
    any_cx = False
    for n in ns:
        for k, r in (('typed', n['typed_replay']), ('translator', n['dyn_replay'])):
            if r and r.get('rows'):
                any_cx = True
                for row_ in r['rows'][:2]:
                    o.append(f"- `{n['name']}` ({k}): input `{json.dumps(row_['input'])[:160]}` expected `{json.dumps(row_['expected'])[:100]}` got `{json.dumps(row_['got'])[:100]}`")
    if not any_cx:
        o.append('- none.')
    o.append('')
    o.append('## Architecture (crate layout)')
    o.append(f"Crate `{L.get('crate_name')}` in `e2e/out/{lib}/crate/`:")
    for m, ids in (L.get('mods') or {}).items():
        o.append(f'- `src/{m}/` from the original file `{G.nodes[ids[0]]["file"]}`: ' + ', '.join(G.nodes[i]['name'] for i in ids))
    if L.get('dyn_any'):
        o.append('- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).')
    o.append('- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.')
    o.append('- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. ' + (f"Result: {L['test_result']['passed']} passed, {L['test_result']['failed']} failed." if L.get('test_result') else 'No typed function with plain types, so no recorded-case tests.'))
    if L.get('tests_dropped'):
        o.append('- Test files dropped because they did not compile: ' + ', '.join(L['tests_dropped']))
    o.append('')
    o.append('## Build and test')
    o.append('```')
    o.append(f'cd e2e/out/{lib}/crate')
    o.append('cargo build --release')
    o.append('cargo test --release')
    o.append('```')
    o.append(f'Re-run the whole migration: `e2e/migrate.sh {lib}`')
    o.append('')
    o.append('## How the model decided (training log)')
    o.append(f'- Decisions logged for this library: {row["decisions"]} (state, scores, decision, outcome) in `e2e/out/{lib}/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.')
    o.append(f'- Policy: simple scored rule `rule-v1`. A learned policy can replace it.')
    p = E2E + f'out/{lib}/MIGRATION_REPORT.md'
    open(p, 'w', encoding='utf8').write('\n'.join(o) + '\n')
    return p
