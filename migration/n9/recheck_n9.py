"""PR4: re-run the prover (same call as e2e/mind.py prove_glue, same limits) on every function that is PROVEN in the e2e graphs now,
with the CURRENT glue (pv_pr4 soundness fixes). usage: python recheck.py OUT.jsonl WORKER NWORKERS  (libraries split between workers)"""
import sys, os, json, glob, re, time, subprocess, importlib.util
AI = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[1].as_posix()) + '/')
spec = importlib.util.spec_from_file_location('mind', AI + 'e2e/mind.py'); M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)
CFG = json.load(open(AI + 'e2e/config.json'))
GLUE = os.environ.get('N9_GLUE', AI + 'e2e/pv_glue.py')
def prove_glue(lib, name, pf, types, ret, timeout):
    cmd = [sys.executable, GLUE, 'one', '4', lib, name, os.path.abspath(pf), json.dumps(types), ret]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, env=dict(os.environ, OMP_NUM_THREADS='2', **CFG.get('p2_env', {})), creationflags=M.IDLE, encoding='utf8', errors='replace')
        r = next((json.loads(l[9:]) for l in (p.stdout or '').splitlines() if l.startswith('P2RESULT ')), None)
        r = r or {'verdict': 'UNKNOWN', 'why': 'no result: ' + (p.stderr or '')[-200:]}
        if 'DISAGREEMENT' in (p.stderr or ''): r['disagree'] = True
    except subprocess.TimeoutExpired:
        r = {'verdict': 'UNKNOWN', 'why': 'timeout'}
    subprocess.run(['taskkill', '/F', '/IM', 'one_%s_*' % lib], capture_output=True)
    return r
out, w, nw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
import ctypes
def free_gb():
    class MS(ctypes.Structure): _fields_=[('l',ctypes.c_ulong),('ml',ctypes.c_ulong),('tp',ctypes.c_ulonglong),('ap',ctypes.c_ulonglong),('tpf',ctypes.c_ulonglong),('apf',ctypes.c_ulonglong),('tv',ctypes.c_ulonglong),('av',ctypes.c_ulonglong),('ae',ctypes.c_ulonglong)]
    m=MS(); m.l=ctypes.sizeof(MS); ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)); return m.ap/2**30
ONLY = os.environ.get('N9_ONLY')
done = set()
if os.path.exists(out):
    for l in open(out, encoding='utf8'): done.add(json.loads(l)['key'])
libs = sorted({json.load(open(f, encoding='utf8')) and f.split(os.sep)[-2] if False else os.path.basename(os.path.dirname(f)) for f in glob.glob(AI + 'e2e/out/*/graph.json')})
mine = [l for i, l in enumerate(libs) if i % nw == w]
os.makedirs(AI + 'n9/rchk', exist_ok=True)
for lib in mine:
    g = json.load(open(AI + f'e2e/out/{lib}/graph.json', encoding='utf8'))
    for n in g.values():
        if n.get('kind') != 'fn' or n.get('level') != 'PROVEN': continue
        key = n['lib'] + '/' + n['name']
        if ONLY and key != ONLY: continue
        if free_gb() < 3.0: print('LOWMEM STOP free=%.1f GB before %s' % (free_gb(), key), flush=True); sys.exit(3)
        if key in done: continue
        t = n['typed']
        pf = AI + 'n9/rchk/pf_%s_%s.rs' % (n['lib'], re.sub('[^0-9A-Za-z]', '_', n['name']))
        open(pf, 'w', encoding='utf8').write(M.t3_to_t2_layout(open(t['rs'], encoding='utf8').read()))
        t0 = time.time()
        r = prove_glue(n['lib'], n['name'], pf, t['types'], t['ret'], CFG['p2_timeout_s'])
        rec = dict(disagree=r.get('disagree'), key=key, verdict=r.get('verdict'), why=r.get('why'), secs=round(time.time() - t0), tests=r.get('tests'))
        open(out, 'a', encoding='utf8').write(json.dumps(rec) + '\n')
        print(rec, flush=True)
print('RDONE', flush=True)
