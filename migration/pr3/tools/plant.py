"""pr3 plant check: pr2/tools/plant.py with loop invariants ON and the proof time limits from the caller env (so a planted loop bug can show a false proof).
usage: python plant.py NPLANT lib/name ...  -> C:/Users/ilver/Desktop/AI/pv4/data/p2out/rust_plant_pr2_<lib>_<name>.json (+ pr3/out/plant_<lib>_<name>.log)"""
import sys, os, json, re, time, subprocess, importlib.util
AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/')
spec = importlib.util.spec_from_file_location('mind', AI + 'e2e/mind.py'); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
T4 = {x['key']: x for x in json.load(open(AI + 't4/ty1/out/results.json', encoding='utf8'))}
RD = AI + 'pr3/rdir'; os.makedirs(RD, exist_ok=True)
npl = sys.argv[1]
for key in sys.argv[2:]:
    lib, nm = key.split('/'); t = T4[key]
    base = lib + '__' + re.sub(r'\W', '_', nm)
    open(RD + '/' + base + '.rs', 'w', encoding='utf8').write(M.t3_to_t2_layout(open(AI + 't4/ty1/out/rust/' + base + '.rs', encoding='utf8').read()))
    resf = AI + f'pr3/tmp/res_{base}.json'
    json.dump([dict(lib=lib, name=nm, status='typed-pass', types=t['params'], retType=t['ret'])], open(resf, 'w'))
    tag = '_pr3_' + base
    env = dict(os.environ, MAX_HANG='3', OMP_NUM_THREADS='2', P2TAG=tag, P2ONLY=nm, PV_RES=resf, PV_RDIR=RD)   # PR3: same limits as the proof (env LONG_* passed by caller), loop invariants ON so a loop plant can come out PROVEN if the prover is unsound
    t0 = time.time(); logp = AI + 'pr3/out/plant_' + base + '.log'
    with open(logp, 'w') as log:
        try:
            subprocess.run([sys.executable, AI + 'e2e/pv_glue.py', 'plant', '4', '-', npl], stdout=log, stderr=subprocess.STDOUT, timeout=int(os.environ.get('PR3_PT', '3600')), env=env, creationflags=0x40)
        except subprocess.TimeoutExpired:
            log.write('PLANT RUN TIMEOUT\n')
    for im in ('one_*', lib + '__*'):
        subprocess.run(['taskkill', '/F', '/T', '/IM', im], capture_output=True)
    out = AI + 'pv4/data/p2out/rust_plant' + tag + '.json'
    res = json.load(open(out)) if os.path.exists(out) else []
    print(key, round(time.time() - t0), 's', [(r['kind'], r['final'], (r.get('why') or '')[:60]) for r in res], flush=True)
