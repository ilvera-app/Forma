"""Did lower synthetic error translate into more correct first choices? Post-run diagnostic."""
from collections import Counter,defaultdict
import numpy as np
from forma.paths import read,key,sha,seal,require
from . import night as n
from .night_review import material
import sys


def run(name):
    folder,meta,models=material(name)
    curve=read(folder/"curve.json")
    tests=defaultdict(list)
    for pin in curve["exercise"]:
        seed=pin["seed"]
        batch,record=n.generated(seed,120)
        require(record==pin,"Changed exercises")
        for q,items in batch.items():tests[q].extend(items)
    def score(net):
        results={}
        for q,b in tests.items():
            first=[];selectable=0;err=[]
            for row in b:
                x=net.read(q,row.x)
                first.append(int(row.y[x.order()[0]]==1))
                selectable+=int(row.y.max()==1)
                err.append(float(np.mean((x.p-row.y)**2)))
            results[q]=dict(n=len(b),possible=selectable,chosen=sum(first),loss=np.mean(err),hits=first)
        return results
    final={k:score(v)for k,v in models.items()}
    for tag,stats in final.items():
        brier=float(np.mean([v["loss"]for v in stats.values()]))
        ref=curve["original"]if tag=="old"else curve["rows"][-1][tag]
        require(abs(brier-ref["synthetic"]["brier"])<1e-8,"Curve mismatch")
        print(tag,{q:[v["n"],v["possible"],v["chosen"]]for q,v in stats.items()})
    rows=[]
    for i in range(1,meta["block"]+1):
        block=read(folder/"blocks"/f"{i:05d}.json")
        def answers(t):
            model=n.Joint(n.ROOT/name/block["outputs"][t]["name"])
            require(model.identity==block["outputs"][t]["hash"],"Changed model")
            return sum(v["chosen"]for v in score(model).values())
        rows.append([block["global_steps"],answers("student"),answers("random")])
    print(rows)
    print(seal(folder/"practice-choices.json",dict(curve=sha(folder/"curve.json"),code=sha(__file__),final=final,
        rows=rows,columns=["step","student","random"],scope="Same generated choices as the curve. Secondary diagnostic.")))


if __name__=="__main__":run(sys.argv[1])
