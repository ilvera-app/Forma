"""pr1 plant check: plant bugs into the newly proven typed Rust (copied pv4 plant mode, same env as pv4/plant_loop.sh) and prove each mutant.
usage: python plant.py NPLANT name ...  -> pr1/pv4c/data/p2out/rust_plant_pr1_<name>.json"""
import sys, os, subprocess, time
AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/')
npl = sys.argv[1]
for nm in sys.argv[2:]:
    env = dict(os.environ, NOINV='1', SUMM='1', RUN_SECS='30', EQ_TOTAL='30', MAX_HANG='3', OMP_NUM_THREADS='2', P2TAG='_pr1_' + nm, P2ONLY=nm)
    t0 = time.time()
    log = open(AI + 'pr1/out/plant_' + nm + '.log', 'w')
    try:
        subprocess.run([sys.executable, 'big.py', 'plant', '4', '-', npl], cwd=AI + 'pr1/pv4c', stdout=log, stderr=subprocess.STDOUT, timeout=int(os.environ.get('PR1_PT', '900')), env=env, creationflags=0x40)
    except subprocess.TimeoutExpired:
        subprocess.run(['taskkill', '/F', '/T', '/IM', 'one_*'], capture_output=True)
        print(nm, 'PLANT RUN TIMEOUT')
    subprocess.run(['taskkill', '/F', '/IM', 'suncalc__*'], capture_output=True); subprocess.run(['taskkill', '/F', '/IM', 'color-diff__*'], capture_output=True)
    log.close()
    print(nm, round(time.time() - t0), 's', open(AI + 'pr1/out/plant_' + nm + '.log').read()[-1500:], flush=True)
