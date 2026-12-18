"""Post-selection replication. Only the first trained revision, no later update."""
from .relation_trial import case,unfamiliar,DOMAINS,encode
from discovery.relation_runtime import RelationMind,torch
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import numpy as np,sys,secrets
D=HOME/"results/relations/replication"
P=STATE/"relations/replication"
N=256
def protocol():
    src={f:sha(HOME/f)for f in ["evaluation/shared_world.py","evaluation/relation_trial.py",
        "evaluation/relations_holdout.py","results/relations/training.json",
        "discovery/relation_learn.py","discovery/relation_model.py","discovery/relation_runtime.py",
        "discovery/relation_bank.py","state/neural_core/joint-2200.pt","state/relations/stage-16.pt"]}
    file=D/"protocol.json"
    if not file.exists():
        seal(file,dict(src=src,tests=[[s,k,secrets.randbits(52)]for s in ["shared","alternate"]for k in DOMAINS for j in range(N)],
            criterion="First trained relation model, unchanged. Require both suites lower positive action gain vs original and fixed, fewer guard failures, and all domains at least original. No promotion on failed checks."))
    p=read(file)
    require(p["src"]==src,"changed")
    return p
def make(s,k,i):
    return (case if s=="shared"else unfamiliar)(k,i)
def setup():
    global agent
    torch.set_num_threads(1)
    agent=RelationMind()
def work(chunk):
    args=list(map(np.stack,zip(*(make(*j)[0]for j in chunk))))
    batch=agent.predict(*args,controls=True)
    records=[]
    for r in batch:
        record={"relation":encode(r["choice"],r["state"])}
        for name in ["original","fixed"]:
            a,e=r[name]
            record[name]=encode(a.argmax(),e)
        records.append(record)
    return records
def run(p):
    jobs=p["tests"]
    if not (P/"predictions.json").exists():
        with ProcessPoolExecutor(5,initializer=setup)as pool:
            seal(P/"predictions.json",sum(pool.map(work,[jobs[i:i+16]for i in range(0,len(jobs),16)]),[]))
    seal(D/"lock.json",dict(pin=sha(D/"protocol.json"),outputs=sha(P/"predictions.json")))
def grade(p):
    f=P/"predictions.json"
    require(read(D/"lock.json")==dict(pin=sha(D/"protocol.json"),outputs=sha(f)),"lock")
    ledger=[]
    seen=set()
    for j,row in zip(p["tests"],read(f),strict=True):
        (x,z,r,q),(target,w)=make(*j)
        require(len(set(map(tuple,np.r_[x,q])))==40 and w.all(1).sum()==1,"invalid")
        require(j[2]not in seen,"seed reuse")
        seen.add(j[2])
        arms={}
        for arm,(a,codes)in row.items():
            succ=int(w[a].all())
            exact=(np.asarray(codes)==encode(0,target)[1])
            arms[arm]=dict(success=succ,guard=int(not w[a,1]),both=succ*int(exact[a]),effects=int(exact.sum()))
        ledger.append(dict(suite=j[0],domain=j[1],scores=arms))
    report={}
    for s in ("shared","alternate"):
        subset=[v for v in ledger if v["suite"]==s]
        groups={}
        for k in (*DOMAINS,"all"):
            rows=[v["scores"]for v in subset if v["domain"]==k or k=="all"]
            groups[k]={a:{q:sum(r[a][q]for r in rows)for q in rows[0][a]}for a in rows[0]}
        total=groups["all"]
        ci={}
        for arm in ["original","fixed"]:
            d=np.array([v["scores"]["relation"]["success"]-v["scores"][arm]["success"]for v in subset]).reshape(5,N)
            rng=np.random.default_rng(411)
            samples=sum(rng.choice(b,(5000,N)).mean(1)for b in d)/5
            ci[arm]=np.quantile(samples,[.025,.975]).tolist()
        passed=all(v[0]>0 for v in ci.values())and total["relation"]["guard"]<total["original"]["guard"]and all(
            t["relation"]["success"]>=t["original"]["success"]for t in groups.values())
        report[s]=dict(groups=groups,ci=ci,passed=passed)
        print(s,total,ci,passed)
        print({k:v["relation"]["success"]-v["original"]["success"]for k,v in groups.items()})
    seal(D/"scores.json",dict(report=report,ledger=ledger,lock=sha(D/"lock.json")))
if __name__=="__main__":
    p=protocol()
    if sys.argv[1]=="run":run(p)
    grade(p)
