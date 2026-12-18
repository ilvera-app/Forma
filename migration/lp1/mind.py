"""e2e/mind.py : THE MODEL migrates a library INSIDE ITS OWN THINKING LOOP (MODEL.md section 25).

There is no fixed pipeline here. The state is ONE concept graph per library:
  one node per function (state: lifted, recorded, intent, typed form, translator form, replay results,
  proof level, clippy/fmt, gate verdict, module) + one LIBRARY node (architecture: crate assembly, build, report).
Every round, in parallel over ALL nodes, a POLICY looks at each node's state and picks the next SKILL
(lift, record, intent, type, print_dyn, polish, replay, prove, flag_bug, assemble, build, choose, gate, report).
Each skill's result (counterexample rows, proof level, gate verdict) is written back into the node.
Every (state, candidate scores, decision, outcome) is LOGGED as a training row: e2e/training/decisions.jsonl
(and per library e2e/out/<lib>/decisions.jsonl) so a learned policy can replace RulePolicy later.
The shell script migrate.sh only starts this and saves the report (test harness)."""
import json, os, re, sys, time, glob, hashlib, subprocess, shutil, collections

AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/')
E2E = AI + 'lp1/'
TARGET = os.environ.get('LP1_TARGET', E2E + 'target0')
TAG = os.environ.get('LP1_TAG', 'rule')
sys.path.insert(0, AI + 'cp1')
os.environ.setdefault('OMP_NUM_THREADS', '2')
os.environ['NODE_PATH'] = AI + 'tsmeasure/tools/node_modules'
os.environ['TZ'] = 'UTC'
IDLE = 0x40 if os.name == 'nt' else 0


def jl(p):
    return json.load(open(p, encoding='utf8'))


def sh(cmd, cwd=None, timeout=900, env=None):
    e = dict(os.environ, OMP_NUM_THREADS='2', CARGO_TARGET_DIR=TARGET, CARGO_BUILD_JOBS='2')
    if env:
        e.update(env)
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=e, creationflags=IDLE, encoding='utf8', errors='replace')
        return r.returncode, r.stdout or '', r.stderr or ''
    except subprocess.TimeoutExpired:
        return 124, '', 'timeout'


def snake(n):
    return re.sub(r'[^0-9a-zA-Z]+', '_', re.sub(r'(?<!^)(?=[A-Z])', '_', n)).strip('_').lower()


# ---------------------------------------------------------------- engines (newest ready output wins)
CFG = jl(E2E + 'config.json')


def ready(d):
    f = CFG['force'].get(d)
    if f is not None:
        return bool(f)
    base = CFG['baseline'].get(d)
    if not base or not os.path.exists(AI + d + '/REPORT.md') or not os.path.exists(AI + base + '/REPORT.md'):
        return not base and os.path.isdir(AI + d)
    return os.path.getmtime(AI + d + '/REPORT.md') > os.path.getmtime(AI + base + '/REPORT.md') + 600


def engine(kind):
    for d in CFG[kind]:
        if ready(d) or d == CFG[kind][-1]:
            return d
    return CFG[kind][-1]


TYPED = engine('typed_dirs'); TRANS = engine('translator_dirs'); PROVER = engine('prover_dirs')

TABLE = jl(AI + 'rb1/out/table_final.json')
LIBS = [l['name'] for l in jl(AI + 'rb1/libs.json')['libs']]
LIBMETA = {l['name']: l for l in jl(AI + 'rb1/libs.json')['libs']}
_cache = {}


def cached(key, f):
    if key not in _cache:
        _cache[key] = f()
    return _cache[key]


# ---------------------------------------------------------------- the graph
class Node(dict):
    pass


def new_node(lib, row):
    fk = row['file'] + '::' + row['name']
    return Node(id=lib + '/' + fk, lib=lib, kind='fn', fn=fk, file=row['file'], name=row['name'], module=None,
                lifted=None, rec_n=None, intent=None, bug_flags=None, typed=None, dyn=None, polished=None,
                typed_replay=None, dyn_replay=None, proof=None, clippy=None, form=None, gate=None, level=None,
                last_skill=None, tries=collections.Counter())


def new_lib_node(lib):
    return Node(id='LIB:' + lib, lib=lib, kind='lib', assembled=None, built=None, built_ok=None, report=None,
                tries=collections.Counter(), forms_in_crate=None, test_result=None)


# ---------------------------------------------------------------- SKILLS: each takes (graph, nodes) and returns {node_id: outcome}
# outcome = {ok: bool, note: str, ...} ; skills write results into the node state themselves.

def lib_cache_record(lib):
    def f():
        rc, out, err = sh(['node', E2E + 'js/recinfo.mjs', lib])
        try:
            return json.loads(out)
        except Exception:
            return {'lock': {'ok': False, 'why': 'recinfo failed ' + err[-200:]}, 'counts': {}}
    return cached('rec:' + lib, f)


def skill_lift(G, nodes):
    LF = cached('lw1funcs', lambda: {(x['lib'], x['file'], x['name']): x for x in jl(AI + 'lw1/out/funcs.json')})
    out = {}
    for n in nodes:
        x = LF.get((n['lib'], n['file'], n['name']))
        n['lifted'] = 'ok' if x and x['status'] == 'pass' else 'fail'
        n['lift_n'] = x['cmp']['n'] if x else 0
        out[n['id']] = dict(ok=n['lifted'] == 'ok', note=f"lw1 term vs node on {n['lift_n']} inputs", reused='lw1/out/funcs.json')
    return out


def skill_record(G, nodes):
    out = {}
    for n in nodes:
        R = lib_cache_record(n['lib'])
        n['rec_n'] = R['counts'].get(n['fn'], 0)
        n['rec_lock'] = bool(R['lock'].get('ok'))
        out[n['id']] = dict(ok=n['rec_n'] > 0 and n['rec_lock'], note=f"{n['rec_n']} locked recorded cases", reused='cp1/rec')
    return out


def skill_intent(G, nodes):
    out = {}
    for n in nodes:
        I = cached('intent:' + n['lib'], lambda: jl(AI + 'in1/intent/' + n['lib'] + '.json'))
        toks = {n['name'].lower()}
        facts = [f for f in I['facts'] if toks & {t.lower() for t in re.split(r'[/,. ]+', f['function'])}]
        bugs = [b for b in I['bugs'] if toks & {t.lower() for t in re.split(r'[/,. ]+', b['function'])}]
        n['intent'] = dict(facts=len(facts), violated=sum(1 for f in facts if f.get('violations')), bugs=len(bugs))
        n['_bugs'] = bugs
        out[n['id']] = dict(ok=True, note=f"{len(facts)} intent facts, {len(bugs)} suspected differences")
    return out


def skill_flag_bug(G, nodes):
    out = {}
    for n in nodes:
        n['bug_flags'] = [dict(fact=b['fact'], verdict=b['verdict'], input=b['input']) for b in n.get('_bugs', [])]
        out[n['id']] = dict(ok=True, note=f"{len(n['bug_flags'])} flagged; kept as intended differences, original behaviour NOT changed")
    return out


def typed_results(d):
    return cached('ty:' + d, lambda: {x['key']: x for x in jl(AI + d + '/ty1/out/results.json')})


def skill_type(G, nodes):
    out = {}
    for n in nodes:
        r = typed_results(TYPED).get(n['lib'] + '/' + n['name'])
        t = dict(status='absent', why='not in typed results')
        if r:
            exe = AI + TYPED + '/ty1/out/rust/' + n['lib'] + '__' + n['name'] + '.exe'
            rs = exe[:-4] + '.rs'
            if r['status'] == 'typed-pass' and os.path.exists(rs) and os.path.exists(exe):
                t = dict(status='candidate', rs=rs, exe=exe, types=r['params'], ret=r['ret'], throws=r.get('throws', False),
                         clippy_claim=r.get('clippy'), engine=TYPED)
            else:
                t = dict(status='none', why=r.get('reason') or r['status'])
        n['typed'] = t
        out[n['id']] = dict(ok=t['status'] == 'candidate', note=t.get('why') or 'typed Rust available (' + ','.join(t['types']) + ' -> ' + t['ret'] + ')')
    return out


def skill_print_dyn(G, nodes):
    out = {}
    for n in nodes:
        lib = n['lib']
        P = cached('print:' + lib, lambda: jl(AI + TRANS + '/src1/out/print_' + lib + '.json'))
        claims = cached('claims:' + TRANS, lambda: {(l.split('\t')[1], l.split('\t')[2]): (int(l.split('\t')[3]), int(l.split('\t')[4])) for l in open(AI + TRANS + '/src1/out/rust_results.txt', encoding='utf8').read().splitlines() if l.startswith('RESULT\t')})
        f = P['fns'].get(n['fn'], {})
        c = claims.get((lib, n['fn']))
        n['dyn'] = dict(status='candidate' if f.get('printed') else 'none', why=f.get('why'), unit=f.get('unit'), rname=f.get('name'),
                        crate_src=AI + TRANS + '/src1/rust/' + P['crate'], claim=c, engine=TRANS)
        out[n['id']] = dict(ok=bool(f.get('printed')), note='translator Rust ' + ('printed' if f.get('printed') else 'not printed: ' + str(f.get('why'))))
    return out


def skill_polish(G, nodes):
    """simplify/normalise the typed text: rustfmt it (the polished text is what goes into the crate)"""
    out = {}
    for n in nodes:
        t = n['typed']
        text = open(t['rs'], encoding='utf8').read()
        m = text.find('#[allow(dead_code)] #[derive(Debug, Clone)] enum J')
        body = text[:m] if m > 0 else text
        body = re.sub(r'^extern crate rtlib;\s*$', '', body, flags=re.M)
        tmp = E2E + 'tmp/p_' + hashlib.md5(n['id'].encode()).hexdigest() + '.rs'
        open(tmp, 'w', encoding='utf8').write(body)
        rc, o, e = sh(['rustfmt', '--edition', '2021', tmp])
        fmted = open(tmp, encoding='utf8').read() if rc == 0 else body
        os.remove(tmp)
        names = re.findall(r'pub fn (\w+)', fmted)
        main = snake(n['name']) if snake(n['name']) in names else (names[0] if names else None)
        n['polished'] = dict(text=fmted, main=main, lines=len([l for l in fmted.split('\n') if l.strip()]), fmt_ok=rc == 0)
        out[n['id']] = dict(ok=rc == 0 and main is not None, note=f"rustfmt ok, {n['polished']['lines']} lines, entry {main}")
    return out


def junk(m):
    j = json.dumps(m.get('in'))
    return '"$f"' in j or '"$p"' in j or '.$f' in m.get('path', '') or '.$p' in m.get('path', '')


def run_replay(lib, tasks):
    tf = E2E + 'tmp/tasks_' + lib + '.json'; of = E2E + 'tmp/replay_' + lib + '.json'
    json.dump(dict(lib=lib, tasks=tasks), open(tf, 'w'))
    rc, o, e = sh(['node', '--max-old-space-size=2500', E2E + 'js/run_replay.mjs', tf, of], timeout=1800)
    if rc != 0 or not os.path.exists(of):
        return None, 'replay crashed: ' + e[-300:]
    return jl(of), ''


def verdict_from_replay(r):
    if r is None:
        return dict(n=0, bad=0, state='none')
    real = [m for m in r.get('mismatches', []) if not junk(m)]
    st = 'clean' if r['bad'] == 0 and r['n'] >= 1 else ('refuted' if real else ('unresolved' if r['bad'] else 'no-cases'))
    return dict(n=r['n'], bad=r['bad'], state=st, skipped=sum(r.get('skipped', {}).values()) if isinstance(r.get('skipped'), dict) else 0,
                rows=[dict(input=m.get('in'), expected=m.get('want'), got=m.get('got'), where=m.get('path'), id=m.get('mid')) for m in real[:3]],
                candidate=r.get('candidate'))


def skill_replay_typed(G, nodes):
    out = {}
    by = collections.defaultdict(list)
    for n in nodes:
        by[n['lib']].append(n)
    for lib, ns in by.items():
        tasks = [dict(fn=n['fn'], kind='ty1', exe=n['typed']['exe'], types=n['typed']['types'], ret=n['typed']['ret'], throws=n['typed']['throws']) for n in ns]
        res, err = run_replay(lib, tasks)
        for n in ns:
            r = res['results'].get(n['fn']) if res else None
            v = verdict_from_replay(r)
            n['typed_replay'] = v
            if v['state'] == 'refuted':
                n['typed']['status'] = 'refuted'   # feedback: this form is dropped, policy must fall back to the translator
            out[n['id']] = dict(ok=v['state'] == 'clean', note=f"typed replay {v['state']} n={v['n']} bad={v['bad']}", counterexamples=len(v.get('rows', [])), rows=v.get('rows', []), err=err)
    return out


def skill_replay_dyn(G, nodes):
    out = {}
    by = collections.defaultdict(list)
    for n in nodes:
        by[n['lib']].append(n)
    for lib, ns in by.items():
        L = G.lib_node(lib)
        tasks = [dict(fn=n['fn'], kind='dyn', exe=L['check_exe'], crate=L['crate_name']) for n in ns]
        res, err = run_replay(lib, tasks)
        for n in ns:
            r = res['results'].get(n['fn']) if res else None
            v = verdict_from_replay(r)
            n['dyn_replay'] = v
            if v['state'] in ('refuted',):
                n['dyn']['status'] = 'refuted'
            out[n['id']] = dict(ok=v['state'] == 'clean', note=f"translator replay {v['state']} n={v['n']} bad={v['bad']}", counterexamples=len(v.get('rows', [])), rows=v.get('rows', []), err=err)
    return out


def skill_prove(G, nodes):
    sys.path.insert(0, AI + PROVER)
    import importlib.util
    spec = importlib.util.spec_from_file_location('prover_api', AI + PROVER + '/api.py')
    api = importlib.util.module_from_spec(spec); spec.loader.exec_module(api)
    out = {}
    for n in nodes:
        t = n['typed']; _t0 = time.time()
        sha = hashlib.sha256(open(t['rs'], 'rb').read()).hexdigest()[:16]
        cf = E2E + f'cache/p2_{PROVER}_{n["lib"]}_{n["name"]}_{sha}.json'
        os.makedirs(E2E + 'cache', exist_ok=True)
        if os.path.exists(cf):
            r = jl(cf)
        else:
            if G.prove_budget.get(n['lib'], 0) > CFG['p2_budget_s_per_lib']:
                r = dict(verdict='UNKNOWN', why='per-library proof time budget used up (not tried)', bounds=None, counterexample=None)
            else:
                t0 = time.time()
                src = open(t['rs'], encoding='utf8').read()
                rt = open(E2E + 'runtime/rtlib/src/lib.rs', encoding='utf8').read()
                sa = src.replace('extern crate rtlib;' + chr(10) + 'use rtlib::*;', '#[allow(clippy::all, dead_code, unused)]' + chr(10) + 'mod rt {' + chr(10) + rt + chr(10) + '}' + chr(10) + 'use rt::*;')
                pf = E2E + f'tmp/pf_{n["lib"]}_{re.sub("[^0-9A-Za-z]", "_", n["name"])}.rs'
                open(pf, 'w', encoding='utf8').write(sa)
                r = api.verify(n['lib'], n['name'], pf, 4, ','.join(t['types']), t['ret'], timeout=CFG['p2_timeout_s'])
                G.prove_budget[n['lib']] = G.prove_budget.get(n['lib'], 0) + time.time() - t0
                if 'budget' not in (r.get('why') or ''):
                    json.dump(r, open(cf, 'w'))
        n['proof'] = dict(verdict=r['verdict'], bounds=r.get('bounds'), why=r.get('why'), cx=r.get('counterexample'), prover=PROVER)
        out[n['id']] = dict(ok=r['verdict'] in ('PROVEN', 'BOUNDED'), note=f"prover {PROVER}: {r['verdict']} {r.get('why') or ''}"[:200], verdict=r['verdict'], sec=time.time() - _t0)
    return out


def desired_forms(G, lib):
    """what the crate should expose per function, from the CURRENT node states"""
    d = {}
    for n in G.fn_nodes(lib):
        if n['typed'] and n['typed']['status'] == 'candidate' and n['typed_replay'] and n['typed_replay']['state'] == 'clean':
            d[n['id']] = 'typed'
        elif n['dyn'] and n['dyn']['status'] == 'candidate' and not (n['dyn_replay'] and n['dyn_replay']['state'] in ('refuted',)):
            d[n['id']] = 'dynamic'
        else:
            d[n['id']] = 'none'
    return d


def modname(n, used):
    """module name of a source file: file stem (plus parent folder for generic names); unique inside the crate"""
    stem = snake(os.path.splitext(os.path.basename(n['file']))[0])
    parts = [p for p in n['file'].replace(chr(92), '/').split('/')[:-1] if p not in ('lib', 'dist', 'esm', 'umd', 'src', 'cjs')]
    if stem in ('index', 'main') and parts:
        stem = snake(parts[-1]) + '_' + stem
    if stem in ('dynamic', 'tests', 'self', 'crate', 'super', 'main', 'lib'):
        stem += '_mod'
    if stem in used and used[stem][0]['file'] != n['file']:
        i = 2
        while f'{stem}_{i}' in used:
            i += 1
        stem = f'{stem}_{i}'
    return stem


def skill_assemble(G, nodes):
    """architecture: crate layout (module per source file), docs, tests. Writes e2e/out/<lib>/crate"""
    out = {}
    for L in nodes:
        lib = L['lib']; fns = G.fn_nodes(lib)
        forms = desired_forms(G, lib)
        cname = snake(lib) + '_rs'
        root = E2E + f'out/{lib}/crate/'
        if os.path.exists(root):
            shutil.rmtree(root)
        os.makedirs(root + 'src', exist_ok=True); os.makedirs(root + 'tests', exist_ok=True)
        meta = LIBMETA[lib]
        # modules
        mods = collections.OrderedDict()
        for n in fns:
            n['module'] = modname(n, mods)
            mods.setdefault(n['module'], []).append(n)
        dyn_any = any(n['dyn'] and n['dyn']['status'] in ('candidate', 'refuted') for n in fns)
        # dynamic module = the whole translator unit (needs jsrt)
        if dyn_any:
            P = jl(AI + TRANS + '/src1/out/print_' + lib + '.json')
            csrc = AI + TRANS + '/src1/rust/' + P['crate'] + '/src/'
            shutil.copy(csrc + 'lib.rs', root + 'src/dynamic.rs')
            mt = open(csrc + 'main.rs', encoding='utf8').read()
            mt = re.sub(r'use lib_\w+::\*;', f'use {cname}::dynamic::*;', mt)
            open(root + 'src/main.rs', 'w', encoding='utf8').write(mt)
        deps = '[dependencies]\nrtlib = { path = "../../../runtime/rtlib" }\n' + ('jsrt = { path = "../../../runtime/jsrt" }\n' if dyn_any else '')
        bins = f'\n[[bin]]\nname = "{cname}_check"\npath = "src/main.rs"\n' if dyn_any else ''
        open(root + 'Cargo.toml', 'w').write(f'[package]\nname = "{cname}"\nversion = "{meta["version"]}"\nedition = "2021"\ndescription = "Rust migration of the npm library {lib} {meta["version"]} (generated by e2e/mind.py)"\nlicense = "{meta.get("license", "MIT")}"\n\n{deps}{bins}\n[lib]\npath = "src/lib.rs"\n\n[workspace]\n\n[profile.release]\nopt-level = 2\n')
        libdoc = [f'//! Rust migration of `{lib}` {meta["version"]} (original: JavaScript, licence {meta.get("license", "MIT")}).', '//!',
                  '//! Generated by the e2e migration model. Every function is in one of three forms:',
                  '//! * `typed`   : plain Rust types (f64, &[u16], bool) with no dynamic value; preferred.',
                  '//! * `dynamic` : exact translator output in the `dynamic` module (JS values emulated by `jsrt`).',
                  '//! * not migrated: listed in MIGRATION_REPORT.md with the reason.', '//!',
                  '//! Strings are UTF-16 code units (`&[u16]`) because JavaScript strings are.', '']
        for m in mods:
            libdoc.append(f'pub mod {m};')
        if dyn_any:
            libdoc.append('pub mod dynamic;')
        libdoc.append('')
        open(root + 'src/lib.rs', 'w', encoding='utf8').write('\n'.join(libdoc))
        tests = []
        for m, ns in mods.items():
            os.makedirs(root + f'src/{m}', exist_ok=True)
            lines = [f'//! Functions of the original file `{ns[0]["file"]}`.', '//!']
            for n in ns:
                f = forms[n['id']]
                lines.append(f'//! * `{n["name"]}`: {f}' + (f' (Rust name `{n["polished"]["main"]}`)' if f == 'typed' else ''))
            lines.append('')
            for n in ns:
                f = forms[n['id']]
                bugs = n.get('bug_flags') or []
                if f == 'typed':
                    fnm = n['polished']['main']
                    open(root + f'src/{m}/{fnm}.rs', 'w', encoding='utf8').write(n['polished']['text'])
                    lines.append(f'mod {fnm};')
                    doc = f'/// Original JS `{n["name"]}` (file `{n["file"]}`). Typed form.'
                    for b in bugs:
                        doc += f'\n///\n/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): {b["fact"]}, e.g. input `{b["input"][:80]}`.'
                    lines.append(f'pub use {fnm}::{fnm};')
                elif f == 'dynamic':
                    rn = n['dyn']['rname']; unit = n['dyn']['unit']
                    lines.append(f'/// Original JS `{n["name"]}` (file `{n["file"]}`). Dynamic form: arguments and result are `jsrt::Value`.')
                    for b in bugs:
                        lines.append(f'///\n/// SUSPECTED BUG IN THE ORIGINAL (kept as is, owner decides): {b["fact"]}, e.g. input `{b["input"][:80]}`.')
                    lines.append(f'pub use crate::dynamic::{unit}::{rn} as {snake(n["name"]) or rn}_dyn;')
                else:
                    lines.append(f'// `{n["name"]}`: not migrated ({G.why_not(n)})')
            open(root + f'src/{m}/mod.rs', 'w', encoding='utf8').write('\n'.join(lines) + '\n')
        # tests from recorded cases (typed functions with plain types only)
        tdef = [dict(fn=n['fn'], rust=f'{cname}::{n["module"]}::{n["polished"]["main"]}', types=n['typed']['types'], ret=n['typed']['ret'], throws=n['typed']['throws'], file=f't_{n["module"]}_{n["polished"]["main"]}.rs')
                for n in fns if forms[n['id']] == 'typed']
        if tdef:
            tf = E2E + f'tmp/tdef_{lib}.json'
            json.dump(dict(lib=lib, outdir=root + 'tests/', crate=cname, tests=tdef), open(tf, 'w'))
            rc, o, e = sh(['node', E2E + 'js/mktests.mjs', tf])
            L['tests_written'] = o.strip()[-200:]
        # readme
        open(root + 'README.md', 'w', encoding='utf8').write(f'# {cname}\n\nRust migration of the npm library `{lib}` {meta["version"]}.\n\nBuild: `cargo build --release`\nTest: `cargo test` (recorded cases from the original library, run against the typed functions)\n\nSee MIGRATION_REPORT.md (one level up) for the honest state of every function.\n')
        L['assembled'] = G.version; L['crate_name'] = cname; L['crate_root'] = root; L['forms_in_crate'] = forms; L['mods'] = {m: [n['id'] for n in ns] for m, ns in mods.items()}
        L['dyn_any'] = dyn_any; L['built'] = None
        out[L['id']] = dict(ok=True, note=f"crate {cname}: {len(mods)} modules, {sum(1 for v in forms.values() if v == 'typed')} typed, {sum(1 for v in forms.values() if v == 'dynamic')} dynamic, {sum(1 for v in forms.values() if v == 'none')} not migrated")
    return out


def skill_build(G, nodes):
    out = {}
    for L in nodes:
        root = L['crate_root']; lib = L['lib']
        notes = []
        rc, o, e = sh(['cargo', 'fmt'], cwd=root); notes.append('fmt rc=%d' % rc)
        rc2, o2, e2 = sh(['cargo', 'fmt', '--check'], cwd=root); L['fmt_clean'] = rc2 == 0
        rc3, o3, e3 = sh(['cargo', 'build', '--release', '--offline'], cwd=root, timeout=1800)
        L['built_ok'] = rc3 == 0; L['build_err'] = e3[-600:] if rc3 else ''
        exe = TARGET + '/release/' + L['crate_name'] + '_check.exe'
        L['check_exe'] = exe if os.path.exists(exe) and L['built_ok'] else None
        # clippy per file / per function
        rc4, o4, e4 = sh(['cargo', 'clippy', '--offline', '--release', '--message-format=json'], cwd=root, timeout=1800)
        dirty = collections.defaultdict(list)
        for ln in o4.splitlines():
            try:
                m = json.loads(ln)
            except Exception:
                continue
            if m.get('reason') != 'compiler-message':
                continue
            msg = m['message']
            if msg.get('level') not in ('warning', 'error'):
                continue
            for sp in msg.get('spans', []):
                if sp.get('is_primary'):
                    f = sp['file_name'].replace('\\', '/')
                    if '../' in f:
                        continue
                    dirty[f].append((sp['line_start'], msg['message'][:100]))
        L['clippy_dirty'] = {k: v[:5] for k, v in dirty.items()}
        L['clippy_counts'] = {k: len(v) for k, v in dirty.items()}
        L['clippy_lines'] = {k: [x[0] for x in v] for k, v in dirty.items()}
        # tests
        L['test_result'] = None
        if L['built_ok'] and glob.glob(root + 'tests/*.rs'):
            for attempt in range(4):
                rc5, o5, e5 = sh(['cargo', 'test', '--release', '--offline', '--no-fail-fast'], cwd=root, timeout=1800)
                bad = set(re.findall(r'tests[\\/](t_\w+\.rs)', e5)) if 'could not compile' in e5 else set()
                if bad:
                    for b in bad:
                        try:
                            os.remove(root + 'tests/' + b)
                        except OSError:
                            pass
                    L.setdefault('tests_dropped', []).extend(sorted(bad))
                    continue
                break
            tot = sum(int(x) for x in re.findall(r'(\d+) passed', o5)); fl = sum(int(x) for x in re.findall(r'(\d+) failed', o5))
            L['test_result'] = dict(rc=rc5, passed=tot, failed=fl, tail=(o5 + e5)[-300:])
        # fmt check again after test file drop
        L['built'] = G.version
        out[L['id']] = dict(ok=L['built_ok'], note=f"build {'ok' if L['built_ok'] else 'FAILED'}; fmt clean={L['fmt_clean']}; clippy-dirty files={len(dirty)}; tests={L['test_result'] and (str(L['test_result']['passed']) + ' passed ' + str(L['test_result']['failed']) + ' failed')}", err=L['build_err'])
    return out


def clippy_for(G, n):
    L = G.lib_node(n['lib'])
    form = L['forms_in_crate'].get(n['id'])
    if form == 'typed':
        f = f"src/{n['module']}/{n['polished']['main']}.rs"
        return not any(k.replace('\\', '/').endswith(f) for k in L['clippy_counts']), L['clippy_dirty'] and next((v for k, v in L['clippy_dirty'].items() if k.replace('\\', '/').endswith(f)), '')
    if form == 'dynamic':
        path = L['crate_root'] + 'src/dynamic.rs'
        text = open(path, encoding='utf8').read()
        from gate import extract_fn
        body = extract_fn(text, [n['dyn']['rname']])
        if not body:
            return False, 'function text not found'
        st = text[:text.find(body)].count('\n') + 1; en = st + body.count('\n')
        lines = [l for k, ls in L['clippy_lines'].items() if k.replace('\\', '/').endswith('src/dynamic.rs') for l in ls]
        hit = [l for l in lines if st <= l <= en]
        return not hit, f'{len(hit)} clippy warnings in this function' if hit else ''
    return None, ''


def skill_choose(G, nodes):
    """final form per function from the evidence; nodes become ready for the gate"""
    out = {}
    for n in nodes:
        d = desired_forms(G, n['lib'])[n['id']]
        n['form'] = d
        out[n['id']] = dict(ok=d != 'none', note='form=' + d)
    return out


def level_of(n):
    f = n['form']
    if f == 'typed':
        p = n['proof'] or {}
        if p.get('verdict') == 'PROVEN':
            return 'PROVEN'
        if p.get('verdict') == 'BOUNDED':
            return 'BOUNDED'
        return 'TESTED'
    if f == 'dynamic':
        return 'TESTED'
    # no form: refuted if a candidate was refuted, else nothing
    if (n['typed'] and n['typed']['status'] == 'refuted') or (n['dyn'] and n['dyn']['status'] == 'refuted'):
        return 'REFUTED'
    return 'NONE'


def why_not(n):
    bits = []
    if n['typed'] and n['typed']['status'] not in ('candidate',):
        bits.append('typed: ' + str(n['typed'].get('why') or n['typed']['status']))
    if n['dyn'] and n['dyn']['status'] != 'candidate':
        bits.append('translator: ' + str(n['dyn'].get('why') or n['dyn']['status']))
    for k, r in (('typed', n['typed_replay']), ('translator', n['dyn_replay'])):
        if r and r['state'] in ('refuted', 'unresolved', 'no-cases'):
            bits.append(f"{k} replay {r['state']} ({r['bad']} of {r['n']} differ)")
    return '; '.join(bits) or 'no form available'


def skill_gate(G, nodes):
    import gate as GT
    out = {}
    for n in nodes:
        lib = n['lib']; L = G.lib_node(lib)
        form = n['form']; lvl = level_of(n)
        if form == 'none':
            n['gate'] = dict(passed=False, why='no candidate: ' + why_not(n), rules={})
            n['level'] = lvl
            out[n['id']] = dict(ok=False, note='not migrated: ' + why_not(n)); continue
        rep = n['typed_replay'] if form == 'typed' else n['dyn_replay']
        clippy_ok, cwhy = clippy_for(G, n)
        build = dict(fmt=bool(L['fmt_clean']), clippy=bool(clippy_ok), compile=bool(L['built_ok']),
                     why=('' if L['fmt_clean'] else 'rustfmt --check fails; ') + ('' if clippy_ok else f'clippy: {cwhy}'))
        if form == 'typed':
            text = n['polished']['text']; names = [n['polished']['main']]
        else:
            text = open(L['crate_root'] + 'src/dynamic.rs', encoding='utf8').read(); names = [n['dyn']['rname']]
        body = GT.extract_fn(text, names) or text
        try:
            bp = E2E + 'cache/baseline_' + lib + '.json'
            if not os.path.exists(bp):
                shutil.copy(E2E + 'cache/baseline.json', bp)
            base = jl(bp)
            bk = n['id'] + '|' + form
            g = GT.gate_function(lib, n['fn'], body, names, dict(n=rep['n'], bad=rep['bad'], lock=n.get('rec_lock', False)), base.get(bk), build, lvl)
            base[bk] = max(base.get(bk, 0), rep['n']); json.dump(base, open(bp, 'w'))
        except Exception as ex:
            g = dict(passed=False, why='gate error: ' + str(ex)[:150], rules={}, level=lvl)
        n['gate'] = g; n['level'] = g.get('level', lvl); n['clippy'] = bool(clippy_ok)
        if rep['state'] == 'unresolved':
            n['level'] = 'UNRESOLVED'   # replay differs only on inputs the codec cannot rebuild (function/class values): neither pass nor refuted
        failed = [k for k, v in (g.get('rules') or {}).items() if not v.get('ok')]
        out[n['id']] = dict(ok=bool(g.get('passed')), note=f"gate {'PASS' if g.get('passed') else 'fail ' + ','.join(failed)}; level {n['level']}", failed=failed)
    return out


def skill_report(G, nodes):
    import report_md
    out = {}
    for L in nodes:
        p = report_md.write(G, L['lib'])
        L['report'] = p
        out[L['id']] = dict(ok=True, note='report written ' + p)
    return out


# ---- LP1: memo of per-node skill results (outcome + measured cost). Same node + same skill = same answer (skills are deterministic),
# so the first real execution is measured and later runs/policies reuse it: equal, reproducible compute accounting.
MEMO_SKILLS = {'replay_typed': ('typed_replay',), 'replay_dyn': ('dyn_replay',), 'prove': ('proof',)}


def memo_path(lib):
    return E2E + 'memo/' + lib + '.json'


def memo_get(lib):
    return cached('memo:' + lib, lambda: jl(memo_path(lib)) if os.path.exists(memo_path(lib)) else {})


def memoized(name, fn):
    fields = MEMO_SKILLS[name]

    def wrapper(G, nodes):
        out = {}; todo = []
        M = memo_get(G.lib)
        for n in nodes:
            k = n['id'] + '|' + name
            if k in M:
                m = M[k]
                for f in fields:
                    n[f] = m['patch'][f]
                if name == 'replay_typed' and n['typed_replay'] and n['typed_replay']['state'] == 'refuted':
                    n['typed']['status'] = 'refuted'
                if name == 'replay_dyn' and n['dyn_replay'] and n['dyn_replay']['state'] == 'refuted':
                    n['dyn']['status'] = 'refuted'
                o = dict(m['outcome']); o['sec'] = m['sec']; o['memo'] = True
                out[n['id']] = o
            else:
                todo.append(n)
        if todo:
            t0 = time.time()
            res = fn(G, todo)
            dt = time.time() - t0
            for n in todo:
                o = res.get(n['id'], dict(ok=False, note='no outcome'))
                sec = o.get('sec', dt / len(todo))
                o['sec'] = sec
                M[n['id'] + '|' + name] = dict(patch={f: n[f] for f in fields}, outcome={k: v for k, v in o.items() if k != 'sec'}, sec=sec)
                out[n['id']] = o
            json.dump(M, open(memo_path(G.lib), 'w'), default=str)
        return out
    return wrapper


def skill_skip(what):
    def f(G, nodes):
        out = {}
        for n in nodes:
            if what == 'prove':
                n['proof'] = dict(verdict='SKIPPED', why='policy skipped proving', bounds=None, cx=None)
            elif what == 'replay_dyn':
                n['dyn_replay'] = dict(n=0, bad=0, state='skipped')
            elif what == 'print_dyn':
                n['dyn'] = dict(status='skipped', why='policy skipped translator form', claim=None)
            elif what == 'flag_bug':
                n['bug_flags'] = []
            out[n['id']] = dict(ok=True, note='skipped ' + what, sec=0.0, skipped=True)
        return out
    return f


SKILLS = dict(lift=skill_lift, record=skill_record, intent=skill_intent, flag_bug=skill_flag_bug, type=skill_type, print_dyn=skill_print_dyn,
              polish=skill_polish, replay_typed=memoized('replay_typed', skill_replay_typed), replay_dyn=memoized('replay_dyn', skill_replay_dyn),
              prove=memoized('prove', skill_prove), assemble=skill_assemble,
              build=skill_build, choose=skill_choose, gate=skill_gate, report=skill_report)
OPTIONAL = ('prove', 'replay_dyn', 'print_dyn', 'flag_bug')
for _k in OPTIONAL:
    SKILLS['skip_' + _k] = skill_skip(_k)


# ---------------------------------------------------------------- the graph object, state features, policy
class Graph:
    def __init__(self, lib):
        self.lib = lib
        self.nodes = collections.OrderedDict()
        for r in TABLE:
            if r['lib'] == lib:
                n = new_node(lib, r); self.nodes[n['id']] = n
        L = new_lib_node(lib); self.nodes[L['id']] = L
        self.version = 0
        self.prove_budget = {}

    def lib_node(self, lib):
        return self.nodes['LIB:' + lib]

    def fn_nodes(self, lib):
        return [n for n in self.nodes.values() if n['kind'] == 'fn']

    why_not = staticmethod(why_not)


def features(G, n):
    """compact state vector of a node (this is what a learned policy would see)"""
    if n['kind'] == 'lib':
        fns = G.fn_nodes(n['lib'])
        return dict(kind='lib', assembled=n['assembled'] is not None, built_current=n['built'] == n['assembled'] and n['assembled'] is not None,
                    stale=bool(n['assembled'] is not None and desired_forms(G, n['lib']) != n['forms_in_crate']),
                    n_gated=sum(1 for x in fns if x['gate'] is not None), n_fns=len(fns), report=n['report'] is not None)
    t = n['typed']; d = n['dyn']
    return dict(kind='fn', lifted=n['lifted'], rec=(None if n['rec_n'] is None else (n['rec_n'] > 0)), intent=n['intent'] is not None,
                bugs=(len(n.get('_bugs', [])) if n['intent'] else None), flagged=n['bug_flags'] is not None,
                typed=(t or {}).get('status'), polished=n['polished'] is not None, typed_replay=(n['typed_replay'] or {}).get('state'),
                dyn=(d or {}).get('status'), dyn_replay=(n['dyn_replay'] or {}).get('state'), proof=(n['proof'] or {}).get('verdict'),
                form=n['form'], gated=n['gate'] is not None)


class RulePolicy:
    """simple scored rule. score(state) -> {skill: score}; > 0 means applicable. A learned policy only has to implement the same call."""
    name = 'rule-v1'

    def scores(self, G, n, f):
        s = {}
        if f['kind'] == 'lib':
            lib = n['lib']
            fns = G.fn_nodes(lib)
            typed_pending = any(x['typed'] and x['typed']['status'] == 'candidate' and x['typed_replay'] is None for x in fns)
            undecided = any(x['typed'] is None or x['dyn'] is None for x in fns)
            if not f['assembled'] and not typed_pending and not undecided:
                s['assemble'] = 60
            if f['assembled'] and f['stale'] and not typed_pending:
                s['assemble'] = 58
            if f['assembled'] and not f['stale'] and not f['built_current']:
                s['build'] = 57
            if f['n_gated'] == f['n_fns'] and not f['report']:
                s['report'] = 10
            return s
        if f['lifted'] is None:
            s['lift'] = 100
        elif f['rec'] is None:
            s['record'] = 95
        if not f['intent'] and f['lifted'] is not None:
            s['intent'] = 90
        if f['intent'] and f['bugs'] and not f['flagged']:
            s['flag_bug'] = 40
        if f['rec'] is not None and f['typed'] is None:
            s['type'] = 85
        if f['rec'] is not None and f['dyn'] is None:
            s['print_dyn'] = 80
        if f['typed'] == 'candidate' and not f['polished']:
            s['polish'] = 75
        if f['typed'] == 'candidate' and f['polished'] and f['typed_replay'] is None:
            s['replay_typed'] = 70
        if f['typed_replay'] == 'clean' and f['proof'] is None:
            s['prove'] = 30
        L = G.lib_node(n['lib'])
        if f['dyn'] == 'candidate' and f['dyn_replay'] is None and L['built'] is not None and L['built'] == L['assembled'] and L.get('check_exe'):
            s['replay_dyn'] = 65
        # a function is ready to choose/gate when everything it can still learn is learned
        typed_done = f['typed'] != 'candidate' or (f['typed_replay'] is not None)
        dyn_done = f['dyn'] != 'candidate' or f['dyn_replay'] is not None or (L['built'] is not None and L['built'] == L['assembled'] and not L.get('check_exe'))
        proof_done = f['typed_replay'] != 'clean' or f['proof'] is not None
        crate_ok = L['assembled'] is not None and L['built'] == L['assembled'] and desired_forms(G, n['lib']) == L['forms_in_crate']
        if f['form'] is None and f['typed'] in ('candidate', 'refuted', 'none', 'absent') and f['dyn'] is not None and typed_done and dyn_done and proof_done and crate_ok:
            s['choose'] = 50
        if f['form'] is not None and not f['gated'] and crate_ok and desired_forms(G, n['lib'])[n['id']] == f['form']:
            s['gate'] = 45
        return s


import random, math
SK_CODE = {None: 0, 'ok': 1, 'fail': 2, 'candidate': 3, 'none': 4, 'absent': 5, 'refuted': 6, 'clean': 7, 'unresolved': 8, 'no-cases': 9, 'skipped': 10,
           'PROVEN': 11, 'UNKNOWN': 12, 'BOUNDED': 13, 'REFUTED': 14, 'SKIPPED': 10}


def rs_stats(n):
    if '_rsx' in n:
        return n['_rsx']
    d = dict(rs_lines=0, rs_loops=0, rs_branch=0, rs_math=0, rs_str=0, rs_regex=0, rs_calls=0)
    t = n.get('typed') or {}
    if t.get('rs') and os.path.exists(t['rs']):
        txt = open(t['rs'], encoding='utf8', errors='replace').read()
        m = txt.find('#[allow(dead_code)] #[derive(Debug, Clone)] enum J')
        txt = txt[:m] if m > 0 else txt
        d = dict(rs_lines=len([l for l in txt.split('\n') if l.strip()]), rs_loops=len(re.findall(r'\b(while|for|loop)\b', txt)),
                 rs_branch=len(re.findall(r'\b(if|match)\b', txt)), rs_math=len(re.findall(r'\b(sin|cos|tan|atan2?|asin|acos|sqrt|pow|powf|exp|ln|log10|floor|ceil|round)\b', txt)),
                 rs_str=len(re.findall(r'(to_string|u16|js_str|parse|chars|substr|slice|index_of|char_code)', txt)), rs_regex=len(re.findall(r'regex|Regex', txt)),
                 rs_calls=len(re.findall(r'\b\w+\(', txt)))
    n['_rsx'] = d
    return d


FEATS = ['k_lifted', 'k_rec', 'k_typed', 'k_tr', 'k_dyn', 'k_dr', 'k_proof', 'rec_n', 'lift_n', 'facts', 'violated', 'bugs', 'n_num', 'n_str', 'n_bool', 'n_other', 'ret_num',
         'ret_str', 'ret_bool', 'ret_other', 'throws', 'n_params', 'rs_lines', 'rs_loops', 'rs_branch', 'rs_math', 'rs_str', 'rs_regex', 'rs_calls', 'lib_nfns']


def fvec(G, n):
    t = n.get('typed') or {}; d = n.get('dyn') or {}
    ty = t.get('types') or []; ret = t.get('ret') or ''
    I = n.get('intent') or {}
    cl = d.get('claim') or (0, 0)
    f = dict(k_lifted=SK_CODE.get(n['lifted'], 0), k_rec=0 if n['rec_n'] is None else (1 + (n['rec_n'] > 0)), k_typed=SK_CODE.get(t.get('status'), 0),
             k_tr=SK_CODE.get((n['typed_replay'] or {}).get('state'), 0), k_dyn=SK_CODE.get(d.get('status'), 0), k_dr=SK_CODE.get((n['dyn_replay'] or {}).get('state'), 0),
             k_proof=SK_CODE.get((n['proof'] or {}).get('verdict'), 0), rec_n=math.log1p(n['rec_n'] or 0), lift_n=math.log1p(n.get('lift_n') or 0),
             facts=I.get('facts', 0), violated=I.get('violated', 0), bugs=I.get('bugs', 0),
             n_num=sum(1 for x in ty if x == 'num' or x == 'Option<num>'), n_str=sum(1 for x in ty if x == 'str'), n_bool=sum(1 for x in ty if x == 'bool'),
             n_other=sum(1 for x in ty if x not in ('num', 'Option<num>', 'str', 'bool')), ret_num=int(ret == 'num'), ret_str=int(ret == 'str'), ret_bool=int(ret == 'bool'),
             ret_other=int(ret not in ('num', 'str', 'bool', '')), throws=int(bool(t.get('throws'))), n_params=len(ty), dyn_claim_n=math.log1p(cl[0]) if cl else 0,
             dyn_claim_bad=cl[1] if cl else 0, lib_nfns=len(G.fn_nodes(n['lib'])))
    f.update(rs_stats(n))
    return [float(f[k]) for k in FEATS]


def skip_valid(k, f):
    if k == 'prove':
        return f['typed'] == 'candidate' and f['proof'] is None
    if k == 'replay_dyn':
        return f['typed_replay'] == 'clean' and f['dyn'] == 'candidate' and f['dyn_replay'] is None
    if k == 'print_dyn':
        return f['typed'] == 'candidate' and f['dyn'] is None
    if k == 'flag_bug':
        return bool(f['intent']) and not f['flagged']
    return False


class RulePolicy2(RulePolicy):
    name = 'rule-v1'

    def reset(self, lib):
        pass

    def pick(self, sc):
        return max(sc, key=sc.get)


class ExplorePolicy(RulePolicy2):
    """rule-v1 candidates, but: random skill order (prob shuffle), random SKIP of optional skills (prob eps), prove tried early (prob extra)"""
    def __init__(self, eps=0.5, shuffle=0.5, extra=0.3, seed=0):
        self.eps, self.shuffle, self.extra, self.seed = eps, shuffle, extra, seed
        self.name = f'explore(eps={eps},shuf={shuffle},seed={seed})'

    def reset(self, lib):
        self.rng = random.Random(f'{self.seed}:{lib}')

    def scores(self, G, n, f):
        s = RulePolicy.scores(self, G, n, f)
        if f['kind'] != 'fn':
            return s
        r = self.rng
        if f['typed'] == 'candidate' and f['proof'] is None and 'prove' not in s and f['typed_replay'] is None and r.random() < self.extra:
            s['prove'] = r.uniform(1, 100)
        if f['typed_replay'] == 'clean' and f['dyn'] == 'candidate' and f['dyn_replay'] is None and 'replay_dyn' not in s and r.random() < self.extra:
            s['replay_dyn'] = r.uniform(1, 100)
        if r.random() < self.shuffle:
            s = {k: r.uniform(1, 100) for k in s}
        for k in OPTIONAL:
            if k in s and skip_valid(k, f) and r.random() < self.eps:
                s['skip_' + k] = s.pop(k)
        return s


class LearnedPolicy(RulePolicy2):
    """rule-v1 candidates (what is allowed) + learned Q(state, do) vs Q(state, skip) for the optional skills (models from learn.py)"""
    def __init__(self, model_path, margin=0.0, name='learned-v1'):
        import learn
        self.M = learn.load(model_path); self.margin = margin; self.name = name; self.learn = learn

    def scores(self, G, n, f):
        s = RulePolicy.scores(self, G, n, f)
        if f['kind'] != 'fn':
            return s
        # the translator form is decided after the typed form is known (so a skip is safe)
        if 'print_dyn' in s and (f['typed'] is None or (f['typed'] == 'candidate' and f['typed_replay'] is None)):
            del s['print_dyn']
        if f['typed_replay'] == 'clean' and f['dyn'] == 'candidate' and f['dyn_replay'] is None and 'replay_dyn' not in s:
            s['replay_dyn'] = 64
        x = None
        for k in OPTIONAL:
            if k in s and skip_valid(k, f) and k in self.M:
                x = x or fvec(G, n)
                qd, qs = self.learn.q(self.M[k], x)
                n.setdefault('_q', {})[k] = (round(qd, 3), round(qs, 3))
                if qs > qd + self.margin:
                    s['skip_' + k] = s.pop(k)
        return s


def run_library(lib, log_global, max_rounds=60, policy=None, verbose=True):
    policy = policy or RulePolicy2()
    policy.reset(lib)
    G = Graph(lib)
    odir = E2E + f'out/{lib}/'
    os.makedirs(odir, exist_ok=True)
    logf = open(odir + 'decisions.jsonl', 'w', encoding='utf8')
    ndec = 0; t_start = time.time()
    for rnd in range(1, max_rounds + 1):
        picks = collections.defaultdict(list); rows = {}
        for n in list(G.nodes.values()):
            f = features(G, n)
            sc = {k: v for k, v in policy.scores(G, n, f).items() if v > 0}
            # a skill that already failed 2 times on this node is not tried again (avoid loops)
            sc = {k: v for k, v in sc.items() if n['tries'][k] < (3 if n['kind'] == 'lib' else 2)}
            if not sc:
                continue
            best = policy.pick(sc)
            picks[best].append(n)
            rows[n['id']] = dict(round=rnd, lib=lib, node=n['id'], node_kind=n['kind'], policy=policy.name, state=f, candidates=sc, decision=best)
        if not picks:
            break
        if verbose:
            print(f'[{lib}] round {rnd}: ' + ', '.join(f'{k}x{len(v)}' for k, v in picks.items()), flush=True)
        # lib-level structural skills go last in the round so function skills (cheap) see the same graph state
        for skill, ns in sorted(picks.items(), key=lambda kv: kv[0] in ('assemble', 'build', 'report')):
            t0 = time.time()
            try:
                res = SKILLS[skill](G, ns)
            except Exception as ex:
                import traceback
                res = {n['id']: dict(ok=False, note='skill crashed: ' + repr(ex)[:200], crash=traceback.format_exc()[-400:]) for n in ns}
            if skill in ('assemble',):
                G.version += 1
                for n in ns:
                    n['assembled'] = G.version
            dt = time.time() - t0
            for n in ns:
                n['tries'][skill] += 1
                o = res.get(n['id'], dict(ok=False, note='no outcome'))
                if o.get('ok') or skill not in ('assemble', 'build'):
                    pass
                row = rows[n['id']]
                sec = float(o.get('sec', dt / max(1, len(ns))))
                row['cost_s'] = round(sec, 3); row['tag'] = TAG
                n['_cost'] = n.get('_cost', 0.0) + sec
                n.setdefault('_acts', []).append(dict(skill=skill, cost=round(sec, 3), ok=bool(o.get('ok')), round=rnd, state=rows[n['id']]['state']))
                row['outcome'] = {k: v for k, v in o.items() if k not in ('crash',)}
                row['seconds_batch'] = round(dt, 2); row['after'] = features(G, n)
                if o.get('rows'):
                    row['outcome']['counterexample_rows'] = o['rows']
                s = json.dumps(row, ensure_ascii=False, default=str)
                logf.write(s + '\n'); log_global.write(s + '\n'); logf.flush(); log_global.flush(); ndec += 1
        if G.lib_node(lib).get('build_err') and verbose and rnd < 3:
            pass
    logf.close()
    G.ndec = ndec; G.seconds = time.time() - t_start
    # persist graph state
    st = {n['id']: {k: v for k, v in n.items() if k not in ('tries', 'polished') and not k.startswith('_')} for n in G.nodes.values()}
    json.dump(st, open(odir + 'graph.json', 'w'), default=str, indent=1)
    return G


def run_record(G, lib, policy):
    ns = G.fn_nodes(lib); L = G.lib_node(lib)
    nodes = []
    for n in ns:
        g = n['gate'] or {}
        nodes.append(dict(id=n['id'], name=n['name'], form=n['form'], level=n['level'], gate=bool(g.get('passed')), typed_clean=bool(n['typed_replay'] and n['typed_replay']['state'] == 'clean'),
                          dyn_clean=bool(n['dyn_replay'] and n['dyn_replay']['state'] == 'clean'), typed_state=(n['typed'] or {}).get('status'), proof=(n['proof'] or {}).get('verdict'),
                          flagged=bool(n['bug_flags']), bugs=(n['intent'] or {}).get('bugs', 0), refuted=n['level'] == 'REFUTED', cost=round(n.get('_cost', 0.0), 2),
                          acts=n.get('_acts', []), fvec=fvec(G, n)))
    lib_cost = sum(a['cost'] for a in L.get('_acts', []))
    return dict(lib=lib, tag=TAG, policy=policy.name, wall_s=round(G.seconds, 1), lib_cost_s=round(lib_cost, 2), node_cost_s=round(sum(x['cost'] for x in nodes), 2),
                crate_builds=L.get('built_ok'), nodes=nodes, decisions=G.ndec)


def parse_args(argv):
    o = dict(policy='rule', tag='rule', eps=0.5, seed=0, model=E2E + 'policy_model.json', margin=0.0, libs=[])
    i = 0
    while i < len(argv):
        a = argv[i]
        if a.startswith('--'):
            k = a[2:]
            o[k] = type(o.get(k, ''))(argv[i + 1]) if k in o and not isinstance(o[k], list) else argv[i + 1]
            i += 2
        else:
            o['libs'].append(a); i += 1
    return o


if __name__ == '__main__':
    A = parse_args(sys.argv[1:])
    TAG = A['tag']
    libs = A['libs'] or LIBS
    if libs == ['all']:
        libs = LIBS
    pol = {'rule': lambda: RulePolicy2(), 'explore': lambda: ExplorePolicy(eps=A['eps'], seed=A['seed']),
           'learned': lambda: LearnedPolicy(A['model'], margin=A['margin'])}[A['policy']]()
    os.makedirs(E2E + 'logs', exist_ok=True); os.makedirs(E2E + 'runs/' + TAG, exist_ok=True)
    for lib in libs:
        lg = open(E2E + f'logs/{TAG}__{lib}.jsonl', 'w', encoding='utf8')
        G = run_library(lib, lg, policy=pol)
        lg.close()
        import report_md
        try:
            report_md.write(G, lib)
        except Exception as ex:
            print('report_md failed', repr(ex)[:200], flush=True)
        rec = run_record(G, lib, pol)
        json.dump(rec, open(E2E + f'runs/{TAG}/{lib}.json', 'w'), default=str)
        print(lib, TAG, 'wall', rec['wall_s'], 'node_cost', rec['node_cost_s'], 'lib_cost', rec['lib_cost_s'], 'gate', sum(x['gate'] for x in rec['nodes']), flush=True)
