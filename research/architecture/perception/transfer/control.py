"""Replay intact experiment with only a second score collector. Keep first-run outputs."""
import transfer as t
from transfer import *
from collections import Counter
commit=verify()
def load(n):return json.loads((D/n).read_text())
original=load('predictions.json')
scores=Counter()
index=0
def collect(mapping,q,rows):
    global index
    result=t.decide_original(mapping,q,rows)
    if index%2==0:
        i=index//2
        if original[i]['group']=='frozen':
            truth=load('grade.json')[i]['expected']
            matches=sum(set(map(str,q))<=set(r.values()) for r in rows.values())
            scores['hit' if truth and matches==1 else 'miss' if truth else 'false' if matches==1 else 'withheld']+=1
    index+=1
    return result
t.decide_original=t.decide
t.decide=collect
with tempfile.TemporaryDirectory() as td:
    t.D=Path(td)
    t.D=Path(td)/'transfer'
    t.D.mkdir()
    (t.D.parent/'audit').mkdir()
    shutil.copyfile(D.parent/'audit/handoff.json',t.D.parent/'audit/handoff.json')
    app=t.D/'app'
    shutil.copytree(S,app,ignore=shutil.ignore_patterns('.git'))
    exercise(app,t.D/'copy.sqlite',commit)
    for name in ('grade.json','mapping.json'):
        assert json.loads((t.D/name).read_text())==load(name)
    for x,y in zip(original,json.loads((t.D/'predictions.json').read_text()),strict=True):
        assert all(x[k]==y[k] for k in ('result','case','hits','query'))
assert index==344 and sum(scores.values())==168
print('unique linked-row bag on frozen cases',dict(scores))
print('same predictions and native grades reproduced')
