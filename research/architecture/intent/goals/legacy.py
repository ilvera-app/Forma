"""Rerun the frozen Chapter 2 driver in a temporary project, preserving its archive."""
import sys,shutil,tempfile,json
from pathlib import Path
D=Path(__file__).resolve().parent
suite=D.parents[1]/'perception/transfer/selection'
sys.path.insert(0,str(suite))
import bench
bench.checked()
before=bench.manifest(bench.S)
with tempfile.TemporaryDirectory() as td:
    root=Path(td)/'app'
    shutil.copytree(bench.S,root,ignore=shutil.ignore_patterns('.git'))
    assert bench.manifest(root)==before
    replay=bench.exercise(root,Path(td)/'fresh.db')
    assert bench.manifest(root)==before
bench.checked()
assert before==bench.manifest(bench.S)
ref=json.loads((suite/'runs.json').read_text())
assert len(replay)==len(ref)==24
for a,b in zip(replay,ref):
    assert a['tests']==b['tests'] and a['policies']==b['policies']
cases=[c for r in replay for c in r['tests']]
assert len(cases)==240
for policy in ('adaptive','supplied'):
    accepted=[c for c in cases if len(c['predictions'][policy])==1]
    correct=sum(c['eligible'] and c['predictions'][policy]==c['native'] for c in accepted)
    print(policy,'confirmed',correct,'false',len(accepted)-correct,'of',len(cases),'checks')
print('All 240 previous cases reproduced. Source manifest unchanged.')
