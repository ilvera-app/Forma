"""Cross-task estimate of the risk that a visible match will fail. No reference calls."""
import math
from collections import Counter
import numpy as np
from . import discover as d,apprentice
from .paths import sha,read,require

def features(rows,decision):
    ranked=decision["ranked"]
    if not ranked:raise ValueError("No proposal")
    q=ranked[0]
    answers=[y for _,y in rows];sources=[t for x,y in rows for t in x]
    score=q["score"]
    p=q["parts"]
    route=[op for i,v in p if i>=0 for op in v]
    generated=sum(len(v)for i,v in p if i<0)
    def probes():
        for xs,y in rows:
            for j,s in enumerate(xs):
                for v in [s[::-1],s[1:],s[:-1],s+s[:4],s.swapcase()]:
                    if v!=s:yield xs[:j]+[v]+xs[j+1:]
    calls=list(probes())[:20]
    match=[];mass=[];distinct=[];failed=0
    for x in calls:
        results=[d.execute(r["parts"],x)for r in ranked]
        counts=Counter(results)
        failed+=results[0]is None
        match.append(counts[results[0]]/len(results))
        mass.append(int(len(counts)==1))
        distinct.append(len(counts))
    def avg(v):return sum(v)/max(1,len(v))
    vec=[len(ranked),score,min(8.,ranked[1]["score"]-score)if len(ranked)>1 else 8.,
         len(set(answers)),len(set(map(len,answers))),len(set(map(len,sources))),len(rows[0][0]),
         avg(list(map(len,answers))),avg(list(map(len,sources))),max(map(len,answers)),max(map(len,sources)),
         generated,generated/max(1,avg(list(map(len,answers)))),len(q["source"]),q["steps"],
         len(p),len(q["macros"]),q["fragments"],len({i for i,v in p if i>=0}),
         len(d.punctuation(sources)),len(d.punctuation(answers)),avg(match),min(match,default=0),
         avg(mass),avg(distinct),failed/max(1,len(calls)),int(any(s==""for s in answers)),
         int(all(y in x for x,y in rows)),int(all(any(y in s for s in x)for x,y in rows))]
    for op in ("slice","split","pick","replace","keep","join","zfill","reverse","strint","strip"):
        vec.append(sum(o[0]==op for o in route))
    return np.array(vec,dtype="f")

class Scorer:
    def __init__(self,folder,receipts):
        pin=read(receipts/"risk.json")
        f=folder/"risk.npz"
        require(pin["weights"]==sha(f)and pin["features"]==sha(__file__),"Risk signal changed")
        self.model=apprentice.Forest(f)
    def predict(self,rows,plan):
        if not plan["ranked"]:return None
        return float(self.model.predict_proba(features(rows,plan)[None])[0,1])
