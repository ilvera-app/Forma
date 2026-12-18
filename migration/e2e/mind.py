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
E2E = AI + 'e2e/'
sys.path.insert(0, AI + 'cp1')
os.environ.setdefault('OMP_NUM_THREADS', '2')
os.environ['NODE_PATH'] = AI + 'tsmeasure/tools/node_modules'
os.environ['TZ'] = 'UTC'
IDLE = 0x40 if os.name == 'nt' else 0


def jl(p):
    return json.load(open(p, encoding='utf8'))


def sh(cmd, cwd=None, timeout=900, env=None):
    e = dict(os.environ, OMP_NUM_THREADS='2', CARGO_TARGET_DIR=E2E + 'target', CARGO_BUILD_JOBS='2')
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


def lib_extra_record(lib):
    """PR2: extra typed-domain recordings (e2e/rec_extra, real library, hash-locked). None if the library has none."""
    def f():
        if not os.path.exists(E2E + f'rec_extra/{lib}.extra.cases.jsonl'):
            return None
        tf = E2E + f'tmp/xinfo_{lib}.json'; of = E2E + f'tmp/xinfo_{lib}_out.json'
        json.dump(dict(lib=lib, tasks=[]), open(tf, 'w'))
        rc, o, e = sh(['node', E2E + 'js/judge_extra.mjs', tf, of])
        try:
            return jl(of)
        except Exception:
            return {'lock': {'ok': False, 'why': 'judge_extra failed ' + e[-200:]}, 'counts': {}, 'results': {}}
    return cached('xrec:' + lib, f)


def skill_record(G, nodes):
    out = {}
    for n in nodes:
        R = lib_cache_record(n['lib'])
        n['rec_n'] = R['counts'].get(n['fn'], 0)
        n['rec_lock'] = bool(R['lock'].get('ok'))
        X = lib_extra_record(n['lib'])
        n['rec_extra_n'] = (X or {}).get('counts', {}).get(n['fn'], 0)
        if n['rec_extra_n']:
            n['rec_n'] += n['rec_extra_n']
            n['rec_lock'] = n['rec_lock'] and bool((X.get('lock') or {}).get('ok'))   # every recording a verdict uses must be locked
        out[n['id']] = dict(ok=n['rec_n'] > 0 and n['rec_lock'], note=f"{n['rec_n']} locked recorded cases ({n['rec_extra_n']} extra typed-domain)", reused='cp1/rec + e2e/rec_extra')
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
        text = t3_to_t2_layout(open(t['rs'], encoding='utf8').read())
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
        if all(n['typed'].get('engine') == 't4' for n in ns):
            # Reproduce the typed verdict at the current location. Historical
            # absolute executable paths cannot authenticate a relocated run.
            rc, _, err = sh(['node', AI + 't4/gate/judge.mjs', lib], timeout=1800)
            t4j = AI + f't4/gate/out/rejudge_ty1_{lib}.json'
            t4res = jl(t4j) if rc == 0 and os.path.exists(t4j) else {}
            res = {'results': {}}
            for n in ns:
                r = t4res.get(f"{lib}/{n['name']}")
                if r and r.get('lock') is True and r.get('exe') == n['typed']['exe']:
                    res['results'][n['fn']] = r
        else:
            tasks = [dict(fn=n['fn'], kind='ty1', exe=n['typed']['exe'], types=n['typed']['types'], ret=n['typed']['ret'], throws=n['typed']['throws']) for n in ns]
            res, err = run_replay(lib, tasks)
        # PR2: the same typed exe also replays the extra typed-domain recordings (e2e/rec_extra); results are ADDED (n, bad, mismatches)
        X = lib_extra_record(lib)
        if X and (X.get('lock') or {}).get('ok') and res:
            xs = [n for n in ns if X.get('counts', {}).get(n['fn'])]
            if xs:
                tf = E2E + f'tmp/xtasks_{lib}.json'; of = E2E + f'tmp/xreplay_{lib}.json'
                json.dump(dict(lib=lib, tasks=[dict(fn=n['fn'], exe=n['typed']['exe'], types=n['typed']['types'], ret=n['typed']['ret']) for n in xs]), open(tf, 'w'))
                rc, o, e = sh(['node', '--max-old-space-size=2000', E2E + 'js/judge_extra.mjs', tf, of], timeout=1800)
                XR = jl(of)['results'] if rc == 0 and os.path.exists(of) else {}
                for n in xs:
                    x = XR.get(n['fn'])
                    if not x:
                        continue
                    r0 = res['results'].get(n['fn'])
                    if r0 is None:
                        res['results'][n['fn']] = x
                    else:
                        m = dict(r0); m['n'] = r0['n'] + x['n']; m['bad'] = r0['bad'] + x['bad']
                        m['mismatches'] = list(r0.get('mismatches', [])) + list(x.get('mismatches', []))
                        res['results'][n['fn']] = m
                    n['typed_replay_extra'] = dict(n=x['n'], bad=x['bad'])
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


def t3_to_t2_layout(src):
    """t3 files inline their own runtime; the prover wants the t2 layout (extern crate rtlib + one-line enum J marker)."""
    if 'use rtlib::*;' in src:
        return src
    i = -1
    for d in ('t4', 't3'):
        p = AI + d + '/ty1/rt/rtlib.rs'
        if os.path.exists(p):
            rt = open(p, encoding='utf8').read().rstrip()
            i = src.find(rt[-400:])
            if i >= 0:
                break
    if i < 0:
        return src
    user = src[i + 400:]
    user = re.sub(r'#\[allow\(dead_code\)\]\s*#\[derive\(Debug, Clone\)\]\s*enum J', '#[allow(dead_code)] #[derive(Debug, Clone)] enum J', user)
    return ('#![allow(unused_assignments, unused_mut, unused_parens, unused_labels, non_snake_case)]\n'
            'extern crate rtlib;\nuse rtlib::*;\n' + user)

GLUE_SHA = hashlib.sha256(b''.join(open(E2E + f, 'rb').read() for f in ('pv_glue.py', 'pv_t4helpers.py', 'pv_uni.py', 'pv_abs.py', 'pv_pr3.py', 'pv_pr4.py', 'pv_pr5.py'))).hexdigest()[:16]


def prove_glue(lib, name, pf, types, ret, timeout):
    """PR2: pv4 prover through e2e/pv_glue.py (big stack, types as a JSON list, t4 helper library). Kills test-exe leftovers."""
    cmd = [sys.executable, E2E + 'pv_glue.py', 'one', '4', lib, name, os.path.abspath(pf), json.dumps(types), ret]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=dict(os.environ, OMP_NUM_THREADS='2', **CFG.get('p2_env', {})), creationflags=IDLE, encoding='utf8', errors='replace')
        r = next((json.loads(l[9:]) for l in (p.stdout or '').splitlines() if l.startswith('P2RESULT ')), None)
        r = r or {'verdict': 'UNKNOWN', 'bounds': None, 'counterexample': None, 'why': 'no result: ' + (p.stderr or '')[-200:]}
    except subprocess.TimeoutExpired:
        r = {'verdict': 'UNKNOWN', 'bounds': None, 'counterexample': None, 'why': 'timeout'}
    if os.name == 'nt':
        subprocess.run(['taskkill', '/F', '/IM', 'one_%s_*' % lib], capture_output=True)
    return r


def skill_prove(G, nodes):
    sys.path.insert(0, AI + PROVER)
    import importlib.util
    spec = importlib.util.spec_from_file_location('prover_api', AI + PROVER + '/api.py')
    api = importlib.util.module_from_spec(spec); spec.loader.exec_module(api)
    out = {}
    for n in nodes:
        t = n['typed']
        sha = hashlib.sha256(open(t['rs'], 'rb').read()).hexdigest()[:16]
        cf = E2E + f'cache/p2_{PROVER}_{n["lib"]}_{n["name"]}_{sha}.json'
        cf_old = cf
        if PROVER == 'pv4':
            # PR2: new prover call (glue). New cache key so old wrong-call results are not reused. Exception: an old PROVEN on the
            # same text whose types have no ',' (the old call then passed the same types) is kept, so the time budget goes to the rest.
            cf = E2E + f'cache/p2g_{PROVER}_{n["lib"]}_{n["name"]}_{sha}.json'
            if not os.path.exists(cf) and os.path.exists(cf_old) and not any(',' in x for x in t['types']) and jl(cf_old).get('verdict') == 'PROVEN':
                shutil.copy(cf_old, cf)
        os.makedirs(E2E + 'cache', exist_ok=True)
        if os.path.exists(cf):
            r = jl(cf)
            # PR2 step 4: an 'unsupported' UNKNOWN made by an older glue/model version is tried again (new models only add cases)
            # PR3 B1: a time-limit UNKNOWN made by an older glue is tried again too (pv_abs.py can close goals that timed out)
            if PROVER == 'pv4' and r.get('glue') != GLUE_SHA and ((r.get('verdict') == 'UNKNOWN' and (not r.get('why') or str(r.get('why') or '').startswith(('unsupported', 'error')))) or (not r.get('pr3lim') and (r.get('verdict') == 'BOUNDED' or 'timeout' in str(r.get('why') or '')))):
                os.remove(cf)
        if os.path.exists(cf):
            r = jl(cf)
        else:
            if G.prove_budget.get(n['lib'], 0) > CFG['p2_budget_s_per_lib']:
                r = dict(verdict='UNKNOWN', why='per-library proof time budget used up (not tried)', bounds=None, counterexample=None)
            else:
                t0 = time.time()
                src = open(t['rs'], encoding='utf8').read()
                src = t3_to_t2_layout(src)
                rt = open(E2E + 'runtime/rtlib/src/lib.rs', encoding='utf8').read()
                if PROVER in ('pv2', 'pv3', 'pv4'):
                    sa = src  # pv2's parser needs the 'use rtlib::*;' layout as is
                else:
                    sa = src.replace('extern crate rtlib;' + chr(10) + 'use rtlib::*;', '#[allow(clippy::all, dead_code, unused)]' + chr(10) + 'mod rt {' + chr(10) + rt + chr(10) + '}' + chr(10) + 'use rt::*;')
                pf = E2E + f'tmp/pf_{n["lib"]}_{re.sub("[^0-9A-Za-z]", "_", n["name"])}.rs'
                open(pf, 'w', encoding='utf8').write(sa)
                if PROVER == 'pv4':
                    r = prove_glue(n['lib'], n['name'], pf, t['types'], t['ret'], CFG['p2_timeout_s'])
                else:
                    r = api.verify(n['lib'], n['name'], pf, 4, ','.join(t['types']), t['ret'], timeout=CFG['p2_timeout_s'])
                G.prove_budget[n['lib']] = G.prove_budget.get(n['lib'], 0) + time.time() - t0
                if 'budget' not in (r.get('why') or ''):
                    r['glue'] = GLUE_SHA; r['pr3lim'] = True   # PR3: made with the PR3 time limits (timeouts / BOUNDED are not retried again just because the glue changed)
                    json.dump(r, open(cf, 'w'))
        n['proof'] = dict(verdict=r['verdict'], bounds=r.get('bounds'), why=r.get('why'), cx=r.get('counterexample'), prover=PROVER)
        out[n['id']] = dict(ok=r['verdict'] in ('PROVEN', 'BOUNDED'), note=f"prover {PROVER}: {r['verdict']} {r.get('why') or ''}"[:200], verdict=r['verdict'])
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
        exe = E2E + 'target/release/' + L['crate_name'] + '_check.exe'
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
            bp = E2E + 'cache/baseline.json'
            base = jl(bp) if os.path.exists(bp) else {}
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


SKILLS = dict(lift=skill_lift, record=skill_record, intent=skill_intent, flag_bug=skill_flag_bug, type=skill_type, print_dyn=skill_print_dyn,
              polish=skill_polish, replay_typed=skill_replay_typed, replay_dyn=skill_replay_dyn, prove=skill_prove, assemble=skill_assemble,
              build=skill_build, choose=skill_choose, gate=skill_gate, report=skill_report)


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


def run_library(lib, log_global, max_rounds=60, policy=None, verbose=True):
    policy = policy or RulePolicy()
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
            best = max(sc, key=sc.get)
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


if __name__ == '__main__':
    libs = sys.argv[1:] or LIBS
    if libs == ['all']:
        libs = LIBS
    os.makedirs(E2E + 'training', exist_ok=True)
    mode = 'a' if os.path.exists(E2E + 'training/decisions.jsonl') and len(libs) == 1 else 'a'
    lg = open(E2E + 'training/decisions.jsonl', mode, encoding='utf8')
    summ = {}
    for lib in libs:
        G = run_library(lib, lg)
        import report_md
        report_md.write(G, lib)
        summ[lib] = report_md.summary_row(G, lib)
        json.dump(summ[lib], open(E2E + f'out/{lib}/summary.json', 'w'), indent=1)
        print(lib, json.dumps(summ[lib]), flush=True)
