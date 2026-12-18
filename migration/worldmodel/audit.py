#!/usr/bin/env python3
"""FULL AUDIT.  Rebuilds every proof file from scratch and re-runs every check.  One screen of PASS / FAIL.
   1. the kernel file is byte-identical to the recorded one
   2. every core file compiles: 0 errors, 0 'sorry' warnings
   3. every axiom print lists only the 3 standard axioms (no sorryAx)
   4. every must-fail control block makes Lean fail (no block silently passes); files without control blocks have 0 errors
   5. the real-code slice (lift, print, run in node / Python / C) has 0 mismatches
"""
import os, re, subprocess, sys, time, hashlib, json
W = os.path.dirname(os.path.abspath(__file__))
os.chdir(W)
os.makedirs('c', exist_ok=True)
ROOT = os.path.dirname(W)  # the AI folder (was C:/Users/ilver/Desktop/AI)
LEAN_BIN = os.environ.get('LEAN_BIN', '')
env = dict(os.environ, PATH=(LEAN_BIN + os.pathsep if LEAN_BIN else '') + os.environ['PATH'], LEAN_PATH=W)
KERNEL_SHA = 'a109d06941d54fd4'
CORE = """Kernel Arith M8 TmLang World3 Loose3 Outside3 Intent3 Slots3 Bridge3 Obj3 Plan3 DPlan3 Cost3 Sec3 Lst
Inst8 Inst8L Inst8O Inst8I InstL InstPlan InstPlanD InstPar InstSec ArithX DPlanIdx DPlanFast""".split()
OLD = "WorldModel2 Loose Outside Intent2 Slots Bridge Obj".split()
CHECKS = """CheckK CheckB CheckObj CheckLoose3 CheckOutside3 CheckIntent3 CheckSlots3 CheckObj3 CheckLst CheckPlan3 CheckDPlan3 CheckPar CheckSec CheckDPlanFast""".split()
CTLS = "CtlObj CtlObj3 CtlLst CtlPlan3 CtlDPlan3 CtlPar CtlSec".split()
STD = {'propext', 'Classical.choice', 'Quot.sound'}
res = {'fail': [], 'ok': []}
def say(*a): print(*a, flush=True)
def run(cmd, **k): return subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env, **k)

# 1
sha = hashlib.sha256(open('Kernel.lean', 'rb').read()).hexdigest()[:16]
(res['ok'] if sha == KERNEL_SHA else res['fail']).append(f'kernel sha {sha}')
say('1. kernel sha256', sha, 'PASS' if sha == KERNEL_SHA else 'FAIL')

# 2 build in dependency order
def imports(m):
    return [x for x in re.findall(r'^import\s+(\S+)', open(m + '.lean', encoding='utf-8').read(), re.M) if os.path.exists(x + '.lean')]
order, seen = [], set()
def visit(m):
    if m in seen: return
    seen.add(m)
    for d in imports(m): visit(d)
    order.append(m)
for m in OLD + CORE + CHECKS + CTLS: visit(m)
libs = [m for m in order if m not in CHECKS and m not in CTLS]
t0 = time.time(); bad = []
for m in libs:
    for ext in ('olean',):
        if os.path.exists(f'{m}.olean'): os.remove(f'{m}.olean')
    r = run(['lean', '-o', f'{m}.olean', '-c', f'c/{m}.c', f'{m}.lean'])
    out = r.stdout + r.stderr
    errs = len(re.findall(r'error', out)); sor = len(re.findall(r"declaration uses 'sorry'|sorry", out))
    if r.returncode != 0 or errs or sor: bad.append((m, errs, sor, r.returncode))
say(f'2. built {len(libs)} files from scratch in {time.time()-t0:.0f}s:', 'PASS' if not bad else f'FAIL {bad}')
(res['fail'] if bad else res['ok']).append(f'build {len(libs)} files')

# 3 + 4
def blocks(fn, out):
    errs = [int(m.group(1)) for m in re.finditer(r'^%s:(\d+):\d+: error' % re.escape(fn), out, re.M)]
    lines = open(fn, encoding='utf-8').read().split('\n')
    marks = [(i + 1, re.match(r'--\s*([A-Z]+\d+):', l).group(1)) for i, l in enumerate(lines) if re.match(r'--\s*[A-Z]+\d+:', l)]
    hit = {}
    for e in errs:
        b = None
        for ln, nm in marks:
            if ln <= e: b = nm
        hit[b] = hit.get(b, 0) + 1
    names = [m[1] for m in marks]
    return names, hit, [n for n in names if n not in hit]
tot_axioms = 0; tot_blocks = 0
for f in CHECKS + CTLS:
    r = run(['lean', f + '.lean']); out = r.stdout + r.stderr
    names, hit, missing = blocks(f + '.lean', out)
    ax = re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]", out)
    badax = [(n, a) for n, a in ax if not set(x.strip() for x in a.split(',') if x.strip()) <= STD]
    sorry_ax = 'sorryAx' in out
    outside = hit.get(None, 0)
    ok = (not badax) and (not sorry_ax) and (not missing) and outside == 0
    tot_axioms += len(ax); tot_blocks += len(names)
    say(f'   {f:14s} axiom prints {len(ax):3d} nonstandard {len(badax)} | control blocks {len(names):2d} all fail={not missing} | errors outside blocks {outside}', 'PASS' if ok else 'FAIL')
    (res['ok'] if ok else res['fail']).append(f)
say(f'3/4. {tot_axioms} axiom prints standard-only, {tot_blocks} must-fail control blocks')

# 5 real-code slice (needs node, python3, gcc and the 5 repos cloned under TSMEASURE; skipped if they are not there)
SLICE = os.path.join(W, 'slice')
if not os.path.exists(os.path.join(ROOT, 'tsmeasure', 'cov_all.json')):
    say('5. real-code slice SKIPPED (repos not present here)'); say('SUMMARY: PASS items', len(res['ok']), '| FAIL items', len(res['fail']), res['fail']); sys.exit(1 if res['fail'] else 0)
os.chdir(os.path.join(ROOT, 'slice'))
env2 = dict(env, NODE_PATH=os.path.join(ROOT, 'tsmeasure', 'tools', 'node_modules'), PYTHON=sys.executable)
steps = [['node', 'print.js'], ['node', 'run_diff.js', '500']]
if os.path.isdir(os.path.join(ROOT, 'tsmeasure', 'repos')): steps.insert(0, ['node', 'lift.js', 'lifted.json'])
else: say('5. lift SKIPPED (tsmeasure/repos not cloned): using the saved slice/lifted.json')
for cmd in steps:
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env2)
    last = r.stdout.strip().split('\n')[-1]
    say('5.', ' '.join(cmd[:2]), '->', last[:110])
    if cmd[1] == 'run_diff.js':
        m = re.search(r'TOTAL MISMATCHES (\d+)', r.stdout)
        ok = bool(m) and m.group(1) == '0'
        (res['ok'] if ok else res['fail']).append('real-code diff')
        say('   real-code DIFF', 'PASS' if ok else 'FAIL')

# 6 equivalence-prover proofs (added 2026-11-23): each folder's own check.py must print SUMMARY PASS
for sub, extra in (('equiv_lean', []), ('ieee_lean', []), ('equiv_close', []), ('cert1', ['--quick']), ('cert2', []), ('layers1', []), ('equiv2', []), ('../model/proofs', [])):
    d = os.path.join(ROOT, 'work', sub)
    if not os.path.exists(os.path.join(d, 'check.py')):
        say(f'6. {sub} SKIPPED (no check.py)'); continue
    r = subprocess.run([sys.executable, 'check.py'] + extra, cwd=d, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env)
    ok = r.returncode == 0 and 'SUMMARY PASS' in r.stdout
    say(f'6. {sub}:', 'PASS' if ok else 'FAIL', '|', (r.stdout.strip().split('\n') or [''])[-1][:100])
    (res['ok'] if ok else res['fail']).append(f'proofs {sub}')
say()
say('SUMMARY: PASS items', len(res['ok']), '| FAIL items', len(res['fail']), res['fail'])
sys.exit(1 if res['fail'] else 0)
