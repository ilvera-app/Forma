"""pr2 plant check (pv4 plant method, same env as pv4/plant_loop.sh) through e2e/pv_glue.py on the t4 typed Rust that e2e proved.
usage: python plant.py NPLANT lib/name ...  -> C:/Users/ilver/Desktop/AI/pv4/data/p2out/rust_plant_pr2_<lib>_<name>.json (+ pr2/out/plant_<lib>_<name>.log)"""
import sys, os, json, re, time, subprocess, importlib.util
AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/')
spec = importlib.util.spec_from_file_location('mind', AI + 'e2e/mind.py'); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
T4 = {x['key']: x for x in json.load(open(AI + 't4/ty1/out/results.json', encoding='utf8'))}
RD = AI + 'pr2/rdir'; os.makedirs(RD, exist_ok=True)
npl = sys.argv[1]
for key in sys.argv[2:]:
    lib, nm = key.split('/'); t = T4[key]
    base = lib + '__' + re.sub(r'\W', '_', nm)
    open(RD + '/' + base + '.rs', 'w', encoding='utf8').write(M.t3_to_t2_layout(open(AI + 't4/ty1/out/rust/' + base + '.rs', encoding='utf8').read()))
    resf = AI + f'pr2/tmp/res_{base}.json'
    json.dump([dict(lib=lib, name=nm, status='typed-pass', types=t['params'], retType=t['ret'])], open(resf, 'w'))
    tag = '_pr2_' + base
    env = dict(os.environ, NOINV='1', SUMM='1', RUN_SECS='30', EQ_TOTAL='30', MAX_HANG='3', OMP_NUM_THREADS='2', P2TAG=tag, P2ONLY=nm, PV_RES=resf, PV_RDIR=RD)
    t0 = time.time(); logp = AI + 'pr2/out/plant_' + base + '.log'
    with open(logp, 'w') as log:
        try:
            subprocess.run([sys.executable, AI + 'e2e/pv_glue.py', 'plant', '4', '-', npl], stdout=log, stderr=subprocess.STDOUT, timeout=int(os.environ.get('PR2_PT', '900')), env=env, creationflags=0x40)
        except subprocess.TimeoutExpired:
            log.write('PLANT RUN TIMEOUT\n')
    for im in ('one_*', lib + '__*'):
        subprocess.run(['taskkill', '/F', '/T', '/IM', im], capture_output=True)
    out = AI + 'pv4/data/p2out/rust_plant' + tag + '.json'
    res = json.load(open(out)) if os.path.exists(out) else []
    print(key, round(time.time() - t0), 's', [(r['kind'], r['final'], (r.get('why') or '')[:60]) for r in res], flush=True)
