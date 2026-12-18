"""Unblind the retrospective evidence only after every prediction is locked."""
from inputs import D,RAW,sha
from fit import locks
import numpy as np
from collections import defaultdict
import json

def summary(rows,truth):
    usable=set.intersection(*(set(r['scores']) for r in rows))
    scores={}
    for k in sorted(usable):
        ties=hits=0
        for r in rows:
            value=r['scores'][k]
            if abs(value)<1.e-10:ties+=1
            else:hits+=int((value>0)==truth[r['id']])
        scores[k]=dict(correct=hits,tied=ties,n=len(rows),accuracy=(hits+.5*ties)/len(rows))
    return scores


def cluster(rows,labels):
    def group(r):
        return r['project'] if r['kind']=='visual' else r['id']
    groups=defaultdict(list)
    for row in rows:groups[group(row)].append(row)
    data=[]
    for block in groups.values():
        marks=summary(block,labels)
        data.append([len(block)]+[marks[k]['accuracy']*len(block) for k in ('model','popularity','convention')])
    data=np.array(data)
    rng=np.random.default_rng(952001)
    total=data[rng.integers(len(data),size=(5000,len(data)))].sum(1)
    rate=total[:,1:]/total[:,:1]
    return dict(blocks=len(groups),model=np.quantile(rate[:,0],[.025,.975]).tolist(),
                improvement=np.quantile(rate[:,0]-rate[:,1:].max(1),[.025,.975]).tolist())


def run():
    assert __debug__
    assert locks()==json.loads((D/'locked.json').read_text())
    assert sha(RAW/'sealed.json')==json.loads((D/'partition.json').read_text())['partition']['sealed.json']
    rows=json.loads((D/'forecasts.json').read_text())
    labels=json.loads((RAW/'sealed.json').read_text())
    assert len(rows)==len(labels)==205 and set(labels)=={r['id'] for r in rows}
    assert set(labels.values())=={0,1}
    scores={}
    for title,sub in [('visual',[r for r in rows if r['kind']=='visual']),
                      ('code',[r for r in rows if r['kind']=='code']),
                      ('pooled',rows),('atypical_visual',[r for r in rows if r['outside']])]:
        if not sub:continue
        marks=summary(sub,labels)
        improvement=marks['model']['accuracy']-max(marks[k]['accuracy'] for k in ('popularity','convention'))
        scores[title]=dict(metrics=marks,improvement=improvement,cluster=cluster(sub,labels),
                           passes_numbers=marks['model']['accuracy']>=.70 and improvement>=.10)
        print(title,{k:(m['correct'],m['tied'],round(100*m['accuracy'],2)) for k,m in marks.items()})
    equal={k:float(np.mean([scores[s]['metrics'][k]['accuracy'] for s in ('visual','code')]))
           for k in ('model','convention','popularity')}
    projects={p:summary([r for r in rows if r['project']==p],labels)
              for p in set(r['project'] for r in rows)}
    return dict(lock=sha(D/'locked.json'),cohorts=scores,by_source=projects,equal_weight=equal,
                prospective_human_study=False,release=False)

if __name__=='__main__':
    result=run()
    path=D/'results.json'
    if path.exists():assert result==json.loads(path.read_text())
    else:path.write_text(json.dumps(result,sort_keys=True,indent=2))
