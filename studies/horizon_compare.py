"""Paired effects at fixed budgets. One cluster per package or repository."""
from .horizon_assess import *
from collections import defaultdict


def paired(rows):
    by=defaultdict(list)
    gains=losses=0
    for name,current,base in rows:
        delta=int(bool(current))-int(bool(base))
        gains+=delta==1
        losses+=delta==-1
        by[name].append(delta)
    freq=np.array([len(g)for g in by.values()])
    value=np.array([sum(g)for g in by.values()])
    rng=np.random.default_rng(91027)
    indices=rng.integers(0,len(by),(5000,len(by)))
    est=value[indices].sum(1)/freq[indices].sum(1)
    return dict(n=len(rows),clusters=len(by),wins=gains,losses=losses,delta=(gains-losses)/len(rows),
                interval=np.quantile(est,[.025,.975]).tolist())


def compare():
    ready()
    result={}
    for kind,arms in [("creation",[("integrated","original"),("integrated","adaptive"),("solver","identity"),
                           ("solver","integrated")]),("repair",[("trained","original"),("trained","fixed"),
                           ("trained","wide"),("cautious","trained"),("trained","unchanged")]),
                           ("diagnosis",[("trained","prior"),("trained","unchanged")])]:
        doc=read(RESULT/(kind+".json"))
        scores={}
        for current,base in arms:
            samples=[r for r in doc["ledger"]if current in r["arms"]and base in r["arms"]]
            for group in ["all"]+sorted({r["group"]for r in samples}):
                cut=[r for r in samples if group=="all" or r["group"]==group]
                for label in ["pass","wrong"]:
                    rows=[(r["package"],r["arms"][current]["status"]==label,r["arms"][base]["status"]==label)for r in cut]
                    scores["/".join([group,current,base,label])]=paired(rows)
        if kind!="creation":
            affected={}
            for arm in doc["totals"]["all"]:
                a=Counter()
                for r in doc["ledger"]:
                    baseline=r["arms"]["unchanged"]["status"]
                    ours=r["arms"][arm]
                    if baseline=="wrong":
                        a["needed"]+=1
                        a[ours["status"]]+=1
                        a["exact"]+=ours["measures"].get("exact",0)
                        a["joint"]+=ours["measures"].get("joint",0)
                    elif baseline=="pass":
                        a["baseline_pass"]+=1
                        a["broke"]+=int(ours["status"]=="wrong")
                affected[arm]=a
            scores["affected"]=affected
        result[kind]=scores
    rankings=read(RESULT/"ranking.json")["ledger"]
    scores={}
    for arm in ("path","learned","joint","fusion"):
        for k in (1,5,20):
            scores[arm+"/"+str(k)]=paired([(r["repo"],0<r["rank"][arm]<=k,0<r["rank"]["lexical"]<=k)for r in rankings])
    result["ranking"]=scores
    training=read(PROGRESS/RUN/"metrics.json")
    history=[]
    for r in training["records"]:
        m=r["metrics"]
        history.append(dict(seconds=r["seconds"],step=r["step"],stage=r["phase"],chosen=r["step"]==training["best_step"],**m))
    result["trajectory"]=history
    result["evidence"]={p.name:sha(p)for p in RESULT.glob("*.json")if p.name!="comparison.json"}
    seal(RESULT/"comparison.json",result)
    print("verified",len(history),"checkpoints")


if __name__=="__main__":compare()
