"""PR2: patch e2e/mind.py (backup e2e/mind_before_pr2.py) with PR1's two fixes. Each replaced block must match exactly once."""
p = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/mind.py')
s = open(p, encoding='utf8').read()


def rep(a, b):
    global s
    assert s.count(a) == 1, a[:70]
    s = s.replace(a, b)


rep('''def skill_record(G, nodes):
    out = {}
    for n in nodes:
        R = lib_cache_record(n['lib'])
        n['rec_n'] = R['counts'].get(n['fn'], 0)
        n['rec_lock'] = bool(R['lock'].get('ok'))
        out[n['id']] = dict(ok=n['rec_n'] > 0 and n['rec_lock'], note=f"{n['rec_n']} locked recorded cases", reused='cp1/rec')
    return out''', '''def lib_extra_record(lib):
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
    return out''')

rep('''        for n in ns:
            r = res['results'].get(n['fn']) if res else None
            v = verdict_from_replay(r)
            n['typed_replay'] = v
            if v['state'] == 'refuted':
                n['typed']['status'] = 'refuted'   # feedback''', '''        # PR2: the same typed exe also replays the extra typed-domain recordings (e2e/rec_extra); results are ADDED (n, bad, mismatches)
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
                n['typed']['status'] = 'refuted'   # feedback''')

rep('''                r = api.verify(n['lib'], n['name'], pf, 4, ','.join(t['types']), t['ret'], timeout=CFG['p2_timeout_s'])''', '''                if PROVER == 'pv4':
                    r = prove_glue(n['lib'], n['name'], pf, t['types'], t['ret'], CFG['p2_timeout_s'])
                else:
                    r = api.verify(n['lib'], n['name'], pf, 4, ','.join(t['types']), t['ret'], timeout=CFG['p2_timeout_s'])''')

rep('''        cf = E2E + f'cache/p2_{PROVER}_{n["lib"]}_{n["name"]}_{sha}.json'
        os.makedirs(E2E + 'cache', exist_ok=True)
        if os.path.exists(cf):
            r = jl(cf)''', '''        cf = E2E + f'cache/p2_{PROVER}_{n["lib"]}_{n["name"]}_{sha}.json'
        cf_old = cf
        if PROVER == 'pv4':
            # PR2: new prover call (glue). New cache key so old wrong-call results are not reused. Exception: an old PROVEN on the
            # same text whose types have no ',' (the old call then passed the same types) is kept, so the time budget goes to the rest.
            cf = E2E + f'cache/p2g_{PROVER}_{n["lib"]}_{n["name"]}_{sha}.json'
            if not os.path.exists(cf) and os.path.exists(cf_old) and not any(',' in x for x in t['types']) and jl(cf_old).get('verdict') == 'PROVEN':
                shutil.copy(cf_old, cf)
        os.makedirs(E2E + 'cache', exist_ok=True)
        if os.path.exists(cf):
            r = jl(cf)''')

rep('''def skill_prove(G, nodes):''', '''def prove_glue(lib, name, pf, types, ret, timeout):
    """PR2: pv4 prover through e2e/pv_glue.py (big stack, types as a JSON list, t4 helper library). Kills test-exe leftovers."""
    cmd = [sys.executable, E2E + 'pv_glue.py', 'one', '4', lib, name, os.path.abspath(pf), json.dumps(types), ret]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=dict(os.environ, OMP_NUM_THREADS='2'), creationflags=IDLE, encoding='utf8', errors='replace')
        r = next((json.loads(l[9:]) for l in (p.stdout or '').splitlines() if l.startswith('P2RESULT ')), None)
        r = r or {'verdict': 'UNKNOWN', 'bounds': None, 'counterexample': None, 'why': 'no result: ' + (p.stderr or '')[-200:]}
    except subprocess.TimeoutExpired:
        r = {'verdict': 'UNKNOWN', 'bounds': None, 'counterexample': None, 'why': 'timeout'}
    if os.name == 'nt':
        subprocess.run(['taskkill', '/F', '/IM', 'one_%s_*' % lib], capture_output=True)
    return r


def skill_prove(G, nodes):''')
open(p, 'w', encoding='utf8').write(s)
print('patched')
