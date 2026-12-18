"""Paired comparisons after the lock. Never feeds into selection."""
from evaluation.growth_learning import load
from forma.paths import *
import numpy as np
F=STATE/"inquest-v1"
D=HOME/"results/inquest-v1"
def paired(before,after):
    a,b=map(lambda v:np.asarray(v,dtype=int),(before,after))
    delta=b-a
    return dict(n=len(delta),prior=int(a.sum()),now=int(b.sum()),wins=int(sum(delta>0)),losses=int(sum(delta<0)),
                ci=np.quantile(np.random.default_rng(8145).choice(delta,(20000,len(delta))).mean(1),[.025,.975]).tolist())
def compare():
    hold=load("growth","fresh")
    def score(picks):
        return [bool(ids and v["outcomes"][ids[0]]and all(v["outcomes"][ids[0]]))for v,ids in zip(hold,picks,strict=True)]
    original=score(read(STATE/"structural-v1/restart/pred.json")["constrained"][-1]["choices"])
    report={}
    for name in ("","retained"):
        require(sha(F/name/"roles.json")==read(D/name/"roles-lock.json")["pred"],"protocol")
        picks=read(F/name/"roles.json")[-1]["picks"]
        h=read(D/name/"human/scores.json")["rows"]
        plus=read(D/name/"human/external.json")["rows"]
        def strict(arm):return [r[arm]["strict"]for r in h]
        def confirmed(arm):return [r["n"]>0 and r["results"].get(arm)==r["n"]for r in plus]
        report[name or "unprotected"]=dict(generated=paired(original,score(picks)),
           hidden=paired(strict("updated"),strict("roles")),external=paired(confirmed("updated"),confirmed("roles")))
    print(report)
    seal(D/"paired.json",report)
if __name__=="__main__":compare()
