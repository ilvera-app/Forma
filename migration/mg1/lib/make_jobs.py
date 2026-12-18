"""make_jobs.py: writes the job list for the scaling grid. usage: python make_jobs.py <N_all> <steps> > jobs.txt
Each training cell -> then its whole-project (learned only) run; sampling-loop eval for the largest-data cells."""
import sys
NALL = int(sys.argv[1]); STEPS = int(sys.argv[2]); B = 96
G = (__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/gpu'); PY = 'python'; BASH = '"C:/Program Files/Git/bin/bash.exe"'
MODELS = {'m1': (128, 2), 'm2': (256, 3), 'm3': (512, 3), 'm4': (768, 4)}
DATAS = {'d50k': 50000, 'd200k': 200000, 'dall': NALL}
jobs = []
def add(cmd, dep=None): jobs.append(('AFTER:%d ' % dep if dep is not None else '') + cmd); return len(jobs) - 1
order = [('dall', 'm4'), ('dall', 'm3'), ('dall', 'm2'), ('dall', 'm1'), ('d200k', 'm4'), ('d200k', 'm3'), ('d200k', 'm2'), ('d200k', 'm1'), ('d50k', 'm4'), ('d50k', 'm3'), ('d50k', 'm2'), ('d50k', 'm1')]
tr = {}
for d, m in order:
    H, Ly = MODELS[m]; tag = '%s_%s' % (m, d)
    tr[tag] = add('cd /d %s/lib && %s train_t.py --data all:%d --H %d --layers %d --steps %d --B %d --threads 1 --out ../runs/c_%s.pt > ../runs/c_%s.out 2>&1' % (G.replace('/', '\\'), PY, DATAS[d], H, Ly, STEPS, B, tag, tag))
for d, m in order:
    tag = '%s_%s' % (m, d)
    add('%s %s/loop/run_loop.sh %s %s/runs/c_%s.pt layer 5 12' % (BASH, G, tag, G, tag), tr[tag])
for m in ['m4', 'm3', 'm2', 'm1']:
    tag = '%s_dall' % m
    add('cd /d %s/lib && %s eval_held.py ../runs/c_%s.pt ../runs/ev_%s.jsonl 40 > ../runs/ev_%s.out 2>&1' % (G.replace('/', '\\'), PY, tag, tag, tag), tr[tag])
print('\n'.join(jobs))
