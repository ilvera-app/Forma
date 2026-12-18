"""pr2 prove driver (side check before the official e2e run): t4 typed Rust -> e2e layout -> e2e/pv_glue.py.
usage: python prove.py OUT.json lib/name ...   (PR2_TIMEOUT s, default 240)"""
import sys, os, json, re, time, subprocess, hashlib, importlib.util
AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/')
spec = importlib.util.spec_from_file_location('mind', AI + 'e2e/mind.py'); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
T4 = {x['key']: x for x in json.load(open(AI + 't4/ty1/out/results.json', encoding='utf8'))}
TO = int(os.environ.get('PR2_TIMEOUT', '240'))
outp = sys.argv[1]; res = json.load(open(outp)) if os.path.exists(outp) else {}
for key in sys.argv[2:]:
    lib, name = key.split('/'); t = T4[key]
    rs = AI + 't4/ty1/out/rust/' + lib + '__' + re.sub(r'[^\w]', '_', name) + '.rs'
    pf = AI + f'pr2/tmp/pf_{lib}_{re.sub("[^0-9A-Za-z]", "_", name)}.rs'
    open(pf, 'w', encoding='utf8').write(M.t3_to_t2_layout(open(rs, encoding='utf8').read()))
    cmd = [sys.executable, AI + 'e2e/pv_glue.py', 'one', '4', lib, name, pf, json.dumps(t['params']), t['ret']]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=TO, env=dict(os.environ, OMP_NUM_THREADS='2'), creationflags=0x40)
        r = next((json.loads(l[9:]) for l in p.stdout.splitlines() if l.startswith('P2RESULT ')), {'verdict': 'UNKNOWN', 'why': 'no result: ' + p.stderr[-300:]})
    except subprocess.TimeoutExpired:
        r = {'verdict': 'UNKNOWN', 'why': 'timeout'}
    subprocess.run(['taskkill', '/F', '/IM', 'one_%s_*' % lib], capture_output=True)
    r['seconds'] = round(time.time() - t0, 1); r['rs_sha16'] = hashlib.sha256(open(rs, 'rb').read()).hexdigest()[:16]
    res[key] = r; json.dump(res, open(outp, 'w'), indent=1, default=str)
    print(key, r['verdict'], (r.get('why') or '')[:200], r['seconds'], 's', flush=True)
