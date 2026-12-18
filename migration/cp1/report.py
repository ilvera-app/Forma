"""cp1/report.py: run the GATE over every re-judged output, confirm refutations in node, write out/GATE.json, out/TABLES.md, out/refutations.md
usage: python report.py [--skip-build]"""
import json, os, re, sys, subprocess, collections, glob
sys.path.insert(0, (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/cp1'))
import gate as G
AI = G.AI; CP = G.CP
SKIP_BUILD = '--skip-build' in sys.argv
def merged(kind):
    out = {}
    for p in glob.glob(CP + f'out/rejudge_{kind}.json') + glob.glob(CP + f'out/rejudge_{kind}_*.json'): out.update(G.load(p))
    return out
def snake(n): return re.sub(r'(?<!^)(?=[A-Z])', '_', n).lower().replace('.', '_')
S1 = merged('src1'); TY = merged('ty1'); LW = merged('lw1'); LR = merged('lw1rust')
table = G.load(AI + 'rb1/out/table_final.json')
base_p = CP + 'out/baseline.json'; baseline = G.load(base_p) if os.path.exists(base_p) else {}; newbase = dict(baseline)
tmp = CP + 'tmp/'; os.makedirs(tmp, exist_ok=True)
RES = {'src1': {}, 'ty1': {}, 'lw1': {}, 'lw1rust': {}}
# ---------------- builds ----------------
cargo_build = open(AI + 'src1/out/cargo_build.log', encoding='utf8', errors='ignore').read()
failed_build = set(re.findall(r"could not compile `(lib_\w+)`", cargo_build))
OLDB = G.load(CP + 'out/GATE_build_cache.json') if os.path.exists(CP + 'out/GATE_build_cache.json') else None   # builds are deterministic: reuse the first full build run
clippy_state = {'jsrt': None}
def src1_clippy():
    if OLDB and OLDB['clippy'].get('jsrt') is not None: return OLDB['clippy']['jsrt'], OLDB['clippy'].get('why', '')
    if SKIP_BUILD: return None, 'not run'
    r = subprocess.run(['cargo', 'clippy', '--offline', '--locked', '-j', '2', '-p', 'lib_word_wrap', '--target-dir', CP + 'tmp/clippy_target', '--', '-D', 'warnings'], cwd=AI + 'src1/rust', capture_output=True, text=True, creationflags=0x4000, env=dict(os.environ, OMP_NUM_THREADS='2'))
    err = re.search(r'error[^\n]*\n[^\n]*\n?[^\n]*', r.stderr or '')
    return r.returncode == 0, (r.stderr or '')[-600:]
if S1:
    ok, why = src1_clippy(); clippy_state['jsrt'] = ok; clippy_state['why'] = why
    print('src1 clippy (shared runtime + smallest crate):', ok, why[-200:].replace('\n', ' | '))
    if ok:   # runtime is clean: judge each crate separately
        crate_clippy = {}
        for crate in sorted({e['crate'] for e in S1.values()}):
            r = subprocess.run(['cargo', 'clippy', '--offline', '--locked', '-j', '2', '-p', crate, '--target-dir', CP + 'tmp/clippy_target', '--', '-D', 'warnings'], cwd=AI + 'src1/rust', capture_output=True, text=True, creationflags=0x4000)
            crate_clippy[crate] = r.returncode == 0
        clippy_state['crates'] = crate_clippy
def fn_body(path_text, names):
    return G.extract_fn(path_text, names)
# ---------------- src1 ----------------
pr = {}; fmt_crate = {}
for k, e in S1.items():
    lib = e['lib']; fk = e['fn']
    if lib not in pr: pr[lib] = G.load(AI + f'src1/out/print_{lib}.json')
    info = pr[lib]['fns'].get(fk, {}); crate = e['crate']; libp = AI + f'src1/rust/{crate}/src/lib.rs'
    text = open(libp, encoding='utf8').read() if os.path.exists(libp) else ''
    body = G.extract_fn(text, [info['name']]) if info.get('printed') else None
    if crate not in fmt_crate: fmt_crate[crate] = (False, 'no file') if not os.path.exists(libp) else G.rustfmt_ok(libp)
    fmt = fmt_crate[crate]
    cl = clippy_state.get('crates', {}).get(crate, clippy_state['jsrt']) if clippy_state['jsrt'] is not None else None
    build = dict(fmt=fmt[0], clippy=bool(cl), compile=crate not in failed_build, why=('rustfmt --check fails; ' if not fmt[0] else '') + ('clippy -D warnings fails: shared runtime jsrt does not compile under clippy (error)' if cl is False else ('clippy not run' if cl is None else '')) + ('; rustc -D warnings fails' if crate in failed_build else ''))
    if not info.get('printed') or body is None or e['candidate'] != 'ok': RES['src1'][k] = dict(e=e, body=None, gate=None); continue
    key = 'src1|' + k; bn = baseline.get(key); newbase[key] = e['n'] if bn is None else max(bn, e['n'])
    g = G.gate_function(lib, fk, body, [info['name']], dict(n=e['n'], bad=e['bad'], lock=e['lock']), bn, build, 'TESTED')
    RES['src1'][k] = dict(e=e, gate=g, rust_lines=g['rules']['G5']['rust_lines'])
# ---------------- ty1 ----------------
for k, e in TY.items():
    if e.get('candidate') != 'ok': RES['ty1'][k] = dict(e=e, gate=None); continue
    lib = e['lib']; name = k.split('/', 1)[1]; fk = e['fn']; exe = e['exe']; rs = exe[:-4] + '.rs'
    text = open(rs, encoding='utf8').read(); body = G.extract_fn(text, [name, snake(name)])
    oldr = OLDB['results']['ty1'].get(k, {}).get('gate') if OLDB else None
    if oldr and oldr['rules'].get('G7', {}).get('detail'): build = oldr['rules']['G7']['detail']
    elif SKIP_BUILD: build = None
    else:
        f = G.rustfmt_ok(rs); c = G.clippy_file(rs, tmp + 'ty1_clip.exe'); co = G.compile_file(rs, tmp + 'ty1_c.rmeta')
        build = dict(fmt=f[0], clippy=c[0], compile=co, why=('rustfmt --check fails; ' if not f[0] else '') + (('clippy: ' + c[1]) if not c[0] else '') + ('' if co else '; rustc -D warnings fails'))
    key = 'ty1|' + k; bn = baseline.get(key); newbase[key] = e['n'] if bn is None else max(bn, e['n'])
    g = G.gate_function(lib, fk, body or text, [name], dict(n=e['n'], bad=e['bad'], lock=e['lock']), bn, build, 'TESTED')
    RES['ty1'][k] = dict(e=e, gate=g, rust_lines=g['rules']['G5']['rust_lines'])
# ---------------- lw1 terms (no Rust: G1, G2, G3b, G6) ----------------
for k, e in LW.items():
    if e.get('candidate') != 'ok': RES['lw1'][k] = dict(e=e, gate=None); continue
    key = 'lw1|' + k; bn = baseline.get(key); newbase[key] = e['n'] if bn is None else max(bn, e['n'])
    g = G.gate_function(e['lib'], e['fn'], None, [], dict(n=e['n'], bad=e['bad'], lock=e['lock']), bn, None, 'TESTED')
    RES['lw1'][k] = dict(e=e, gate=g)
# ---------------- lw1 printed Rust (p2 targets) ----------------
for k, e in LR.items():
    if e.get('candidate') != 'ok': RES['lw1rust'][k] = dict(e=e, gate=None); continue
    name = k.split('::', 1)[1]; rs = AI + f"lw1/out/rust/{e['lib']}__{name}.rs"
    text = open(rs, encoding='utf8').read(); body = G.extract_fn(text, ['fn_' + name, name])
    oldr = OLDB['results']['lw1rust'].get(k, {}).get('gate') if OLDB else None
    if oldr and oldr['rules'].get('G7', {}).get('detail'): build = oldr['rules']['G7']['detail']
    elif SKIP_BUILD: build = None
    else:
        f = G.rustfmt_ok(rs); c = G.clippy_file(rs, tmp + 'lr_clip.exe'); co = G.compile_file(rs, tmp + 'lr_c.rmeta')
        build = dict(fmt=f[0], clippy=c[0], compile=co, why=('rustfmt --check fails; ' if not f[0] else '') + (('clippy: ' + c[1]) if not c[0] else '') + ('' if co else '; rustc fails'))
    key = 'lw1rust|' + k; bn = baseline.get(key); newbase[key] = e['n'] if bn is None else max(bn, e['n'])
    lvl = G.p2_level(e)
    g = G.gate_function(e['lib'], e['fn'], body or text, [name], dict(n=e['n'], bad=e['bad'], lock=e['lock']), bn, build, lvl)
    g['false_proof'] = bool(e['p2_final'] == 'PROVEN' and e['bad'] > 0)
    RES['lw1rust'][k] = dict(e=e, gate=g, rust_lines=g['rules']['G5']['rust_lines'])
json.dump(newbase, open(base_p, 'w'))
# ---------------- confirm refutations in node (fresh loads) ----------------
def junk(m):   # mismatches made by things the codec cannot rebuild: function values, class instances
    j = json.dumps(m['in']); return '"$f"' in j or '"$p"' in j or '.$f' in m['path'] or '.$p' in m['path']
cin = []
for kind, d in RES.items():
    for k, r in d.items():
        r['clean_mm'] = [m for m in r['e'].get('mismatches', []) if not junk(m)]
        for m in r['clean_mm'][:6]: cin.append(dict(lib=r['e']['lib'], fn=m['fn'], id=m['id'], mid=m['mid'], kind=kind, **{'in': m['in']}))
json.dump(cin, open(CP + 'out/confirm_in.json', 'w'))
env = dict(os.environ, NODE_PATH=AI + 'tsmeasure/tools/node_modules', TZ='UTC')
r = subprocess.run(['node', '--max-old-space-size=2500', CP + 'confirm.mjs'], capture_output=True, text=True, env=env, cwd=CP); print(r.stdout[-300:], r.stderr[-300:])
CONF = {c['mid']: c for c in G.load(CP + 'out/confirm_out.json')}
for kind, d in RES.items():
    for k, r in d.items():
        ok = []
        for m in r['clean_mm']:
            c = CONF.get(m['mid'])
            if c is None: continue   # not among the 6 checked
            if c['matches_recording'] is False: continue          # real function does not give the recorded answer again: not trusted
            if c['cand_isolated'] is False: continue              # candidate right when loaded fresh: history effect, not a clean refutation
            ok.append(m)
        r['confirmed'] = ok
        r['raw_bad'] = r['e']['bad']
        if r['gate']: r['gate']['confirmed_refuted'] = bool(ok)
# ---------------- tables ----------------
def count(kind):
    d = RES[kind]; t = collections.Counter()
    for k, r in d.items():
        e = r['e']; t['functions'] += 1
        if e.get('claimed_pass') or (kind == 'lw1rust'): t['claimed_pass'] += 1
        if r['gate'] is None: t['no_candidate'] += 1; continue
        t['candidate'] += 1
        if e['n'] == 0: t['no_replayable_cases'] += 1
        if r.get('confirmed'):
            t['refuted'] += 1
            if e.get('claimed_pass') or kind == 'lw1rust': t['claimed_but_refuted'] += 1
        elif e['bad'] > 0: t['mismatch_not_confirmed'] += 1
        elif e['n'] >= 20: t['replay_pass'] += 1
        else: t['too_few_cases'] += 1
        if r['gate']['passed']: t['gate_pass'] += 1
        lv = r['gate']['level']; t['level_' + lv] += 1
        for rk, rv in r['gate']['rules'].items():
            if not rv['ok']: t['fail_' + rk] += 1
        if r['gate'].get('false_proof'): t['false_proof'] += 1
    return t
T = {k: count(k) for k in RES}
json.dump(dict(tables={k: dict(v) for k, v in T.items()}, clippy=clippy_state, results={k: {kk: dict(e={x: y for x, y in vv['e'].items() if x != 'mismatches'}, mismatches=vv['e'].get('mismatches', [])[:5], gate=vv['gate']) for kk, vv in d.items()} for k, d in RES.items()}), open(CP + 'out/GATE.json', 'w'), indent=1)
# refutations.md
L = ['# CP1 refutations: every one with a real input, confirmed by running the REAL function again in node', '']
for kind in ['lw1', 'src1', 'ty1', 'lw1rust']:
    ref = [(k, r) for k, r in RES[kind].items() if r['gate'] and r.get('confirmed')]
    L.append(f'## {kind}: {len(ref)} functions refuted'); L.append('')
    for k, r in ref:
        e = r['e']; claimed = 'claimed pass' if (e.get('claimed_pass') or kind == 'lw1rust') else 'was not a claimed pass'
        L.append(f"### {k}  ({claimed}; {e['bad']} of {e['n']} replayed cases differ, {len(r['clean_mm'])} listed and checked without function/class inputs)")
        for m in r['confirmed'][:2]:
            c = CONF.get(m['mid']); real = json.dumps(c['real'], ensure_ascii=False)[:200] if c else 'not confirmed'
            ok = ('[real function run again on a fresh load gives the recorded answer: YES' + ('; the LW1 term loaded fresh is also wrong on it: YES]' if c and c.get('cand_isolated') else ']')) if c and c['matches_recording'] else ''
            L.append(f"- mismatch id {m['mid']} (source {m['src']}), first differing path `{m['path']}`")
            L.append(f"  - input: `{json.dumps(m['in'], ensure_ascii=False)[:220]}`")
            L.append(f"  - real (node, run again now): `{real}` {ok}")
            L.append(f"  - candidate / recorded want: want `{json.dumps(m['want'], ensure_ascii=False)[:160]}` got `{json.dumps(m['got'], ensure_ascii=False)[:160]}`")
        L.append('')
open(CP + 'out/refutations.md', 'w', encoding='utf8').write('\n'.join(L))
print(json.dumps({k: dict(v) for k, v in T.items()}, indent=1))
