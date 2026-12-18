"""Post-hoc ablation. Replay compact ranks, then remove inferred links and compare within caller."""
import sys
import numpy as np
from forma.call_routes import Routes
from forma.paths import *
from . import route_owner,stdlib_owner
from .route_worker import learn


def predict(index,queries,model):
    rows=[]
    for q in queries:
        ids,n,c=index.shortlist(q)
        require(c<=576,"Exceeded limit")
        if ids:
            scores=model.decision_function(index.features(q,ids))
            ids=sorted(zip(scores,ids),key=lambda p:-p[0])
            rows.append([i for score,(i,v) in ids[:10]])
        else:rows.append([])
    return rows


def run(owner):
    d=owner.OUT
    lock=read(d/"before.json")
    require(owner.sources()==lock["sources"],"Mixed sources")
    docs,x,y,z,test=owner.prepare()
    require(key(test)==lock["questions"],"Changed test")
    train=x+y
    model,_,_=learn(docs,train)
    index=Routes(docs,train+z,"compact")
    queries=[t["q"]for t in test]
    baseline=predict(index,queries,model)
    require(baseline==[v[0]for v in read(d/"compact.json")["rows"]],"Reranking changed")
    index.bridge.clear()
    index.post={k:v for k,v in index.post.items()if k[0]!=4}
    control=predict(index,queries,model)
    seal(d/"direct.json",dict(source=sha(__file__),rows=control))
    data=read(d/"scores.json")
    scores={a:[0<v[0]<=5 for v in rows]for a,rows in data["arms"].items()}
    scores["direct"]=[r["target"]in row[:5] for r,row in zip(test,control,strict=True)]
    summary={}
    for group in ("all","new","known","none"):
        subset=[i for i,g in enumerate(data["groups"])if g==group or group=="all"]
        files=sorted({test[i]["file"]for i in subset})
        f={s:k for k,s in enumerate(files)}
        groups=np.array([f[test[i]["file"]]for i in subset])
        rng=np.random.default_rng(7631113)
        samples=rng.integers(len(files),size=(3000,len(files)))
        counts=np.bincount(groups)[samples].sum(1)
        summary[group]={}
        for arm,values in scores.items():
            delta=np.array([int(scores["compact"][i])-int(values[i])for i in subset])
            totals=np.bincount(groups,weights=delta)[samples].sum(1)
            summary[group][arm]=dict(n=len(subset),files=len(files),correct=sum(values[i]for i in subset),
                gained=int(sum(delta>0)),lost=int(sum(delta<0)),
                ci=np.quantile(totals*100/counts,[.025,.975]).round(2).tolist())
    seal(d/"comparisons.json",summary)
    print(d.name,[(g,t["compact"]["n"],t["compact"]["correct"],t["direct"]["correct"],
        t["no_links"]["correct"],t["no_links"]["ci"])for g,t in summary.items()])


if __name__=="__main__":run((route_owner,stdlib_owner)[int(sys.argv[1])])
