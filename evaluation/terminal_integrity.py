"""Audit scored panels independently, including support overlap and gradient isolation."""
from evaluation.lifted_trial import plan,design,R,G
from evaluation.terminal_owner import draw
from evaluation.shared_world import case
from forma.paths import *
import numpy as np
if __name__=="__main__":
    d=HOME/"results/terminal"
    p=plan(design())
    require(not set(p["training"])&set(p["test"]),"length overlap")
    old={seed for name,seed in design()["systems"]}
    require(not old.intersection(i for k,i in p["systems"]),"identity reuse")
    paired={}
    for t in p["test"]:
        total=0
        for (name,i),seed in zip(p["systems"],p["seeds"][str(t)],strict=True):
            (x,e),_=draw(name,i,seed,p["n"],t,True)
            n=len(x)//2
            require(np.array_equal(x[:n],x[n:])and ((e[:n]!=e[n:]).sum((1,2))==1).all(),"invalid pairs")
            total+=n
        paired[t]=total
    protocols=[read(d/"transfer/protocol.json")["jobs"],read(d/"sparse/design.json")["general"]]
    require(protocols[0]["original"]==protocols[1]["original"],"original")
    jobs=protocols[0]|protocols[1]
    prior=set()
    counts={}
    for name,items in jobs.items():
        require(len(items)==1280 and len(set(tuple(j)for j in items))==1280,"duplicate")
        require(not prior.intersection(tuple(j)for j in items),"seed overlap")
        prior.update(tuple(j)for j in items)
        for job in items:
            (x,z,r,q),_=case(*job)
            require(x.shape==(32,12)and q.shape==(8,12)and not (x[:,None]==q).all(2).any(),"query exposed")
        counts[name]=len(items)
    seal(d/"integrity.json",dict(version=sha(__file__),v1=counts,pairs=paired,systems=len(p["systems"])))
    print(counts,paired)
