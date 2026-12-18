"""Distill earlier searches. No simulator, score, test request or hidden label is imported."""
import json,zlib,sys
from collections import Counter
import numpy as np
from sklearn.ensemble import ExtraTreesClassifier
from sklearn import __version__
from forma.paths import *
from forma import intuition as it,dynamics as d

OUT=it.POLICY.parent


def traces():
    for sub in ("","confirmation","reciprocal"):
        folder=HOME/"results/signal"/sub
        lock=read(folder/"lock.json")
        for idx,h in sorted(lock["archives"].items()):
            path=folder/f"{int(idx):02}.z"
            require(sha(path)==h,"Changed teacher trace")
            data=json.loads(zlib.decompress(path.read_bytes()))
            k=(data.get("signal") or data["hybrid"])["packet"]
            obs={tuple(x):y for x,y in k["records"]}
            reader=d.Instrument(3,lambda x:None,"training",121)
            reader.responses={x:obs[x] for x in it.PREFIX}
            cuts,features=it.describe(reader)
            labels=["omit"]*3
            if k.get("program") and not k["conflicts"]:
                machine=d.Dynamics.restore(k["model"])
                require(all(machine.forecast(x)==y for x,y in obs.items()),"Teacher contradicts observations")
                driver=k["program"][1]["driver"]
                route="driver" if driver else "visible"
                for j,p in enumerate(k["program"]):
                    labels[cuts.index(tuple(p["cut"]))]=("source","target")[j] if driver else "visible"
            else:route="general"
            yield h,features,labels,route,key([reader.responses[x] for x in it.PREFIX])


def fit(x,y):
    forest=ExtraTreesClassifier(n_estimators=96,random_state=30771,max_depth=10,min_samples_leaf=2,
                                   bootstrap=True,oob_score=True,n_jobs=2).fit(x,y)
    trees=[]
    for tree in forest.estimators_:
        t=tree.tree_
        nodes=[]
        for i in range(t.node_count):
            if t.children_left[i]<0:
                v=t.value[i,0]
                nodes.append([[round(float(u/v.sum()),8)for u in v]])
            else:nodes.append([int(t.feature[i]),float(t.threshold[i]),int(t.children_left[i]),int(t.children_right[i])])
        trees.append(nodes)
    model=dict(labels=list(forest.classes_),trees=trees)
    for row,p in zip(x,forest.predict_proba(x)):
        require(np.max(np.abs(np.array(list(it.vote(row,model).values()))-p))<1e-6,"Export error")
    return model,float(forest.oob_score_)


def main():
    dataset=list(traces())
    x=[sum(rows,[]) for _,rows,_,_,_ in dataset]
    y=[label for _,_,_,label,_ in dataset]
    if "shuffle" in sys.argv:
        import random
        random.Random(9485).shuffle(y)
    route,oob=fit(x,y)
    cx=[r for _,rows,_,_,_ in dataset for r in rows]
    cy=[j for _,_,labs,_,_ in dataset for j in labs]
    cuts,_=fit(cx,cy)
    result=dict(route=route,cuts=cuts,teacher=[h for h,*_ in dataset],prefixes=[t[-1] for t in dataset],
                counts=dict(Counter(y)),route_oob=oob,script=sha(__file__),features=sha(it.__file__),version=__version__)
    print(result["counts"],oob)
    print(seal(OUT/("shuffled.json" if "shuffle" in sys.argv else "student.json"),result))

if __name__=="__main__":main()
