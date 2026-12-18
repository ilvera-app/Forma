"""Post-development comparison. Same model for all cases, fresh seeds for both layouts."""
from .recurrent_trial import protocol as earlier,make,DOMAINS,encode,jobs as previous_jobs
from discovery.recurrent_candidate import Verified,torch
from discovery.recurrent_practice import D as ROOT,P as STATE0
from forma.paths import *
import numpy as np,secrets,sys
from concurrent.futures import ProcessPoolExecutor
P=STATE0/"confirm"
D=ROOT/"confirm"
STAGES=["v1","fresh","alternate","software"]

def design():
    p=earlier()
    files={f:sha(HOME/f)for f in ["discovery/recurrent_candidate.py","discovery/recurrent_verify.py","evaluation/recurrent_confirm.py",
        "results/recurrent-v1/benchmark/revision.json"]}
    path=D/"design.json"
    if not path.exists():
        seal(path,dict(files=files,jobs={s:[[k,secrets.randbits(51)]for k in DOMAINS for j in range(256)]
            for s in ["fresh","alternate"]},criterion="Same action score. Require positive lower paired bound on both fresh suites vs frozen. Report noninferiority by domain counts and guard. Separate fixed weight control. Software is a repeated regression check."))
    d=read(path)
    require(files==d["files"],"changed")
    return d

def jobs(p,s):return p["jobs"][s] if s in p["jobs"]else previous_jobs(earlier(),s)
def init():
    global agent
    torch.set_num_threads(1)
    agent=Verified()
def work(arg):
    s,chunk=arg
    data=[]
    for j in chunk:
        packet=make(s,j)
        data.append(None if packet is None else packet[0])
    rows=[v for v in data if v is not None]
    if not rows:return [None]*len(chunk)
    values=agent.predict(*map(np.stack,zip(*rows)),controls=True)
    records=iter([dict(pred={k:encode(a.argmax(),v)for k,(a,v)in row.items()},approved=approved)for row,approved in values])
    return [next(records)if row is not None else None for row in data]

def run(p):
    with ProcessPoolExecutor(5,initializer=init)as pool:
        for s in STAGES:
            tasks0=jobs(p,s)
            path=P/(s+".json")
            if not path.exists():
                chunks=[(s,tasks0[i:i+16])for i in range(0,len(tasks0),16)]
                seal(path,sum(pool.map(work,chunks),[]))
            seal(D/(s+"-lock.json"),dict(protocol=sha(D/"design.json"),outputs=sha(path)))
            print("locked",s,flush=True)

def grade(p,s):
    path=P/(s+".json")
    require(read(D/(s+"-lock.json"))==dict(protocol=sha(D/"design.json"),outputs=sha(path)),"no lock")
    records=read(path)
    ledger=[]
    excluded=[]
    if s=="v1":previous=read(STATE/"relations/evaluation/v1.json")
    for t,(j,row)in enumerate(zip(jobs(p,s),records,strict=True)):
        v=make(s,j)
        if v is None:
            require(row is None,"exclusion")
            excluded.append(j)
            continue
        (x,z,r,q),(target,w)=v
        require(len(set(map(tuple,np.r_[x,q])))==40 and w.all(1).sum()==1,"invalid candidates")
        if s=="v1":require(row["pred"]["frozen"]==previous[t]["16"],"baseline mismatch")
        rec={}
        for arm,(a,codes)in row["pred"].items():
            require(0<=a<8 and len(codes)==8,"invalid")
            exact=(np.asarray(codes)==encode(0,target)[1])
            ok=int(w[a].all())
            rec[arm]=dict(success=ok,guard=int(not w[a,1]),both=ok*int(exact[a]),effects=int(exact.sum()))
        ledger.append(dict(domain=j[0],approved=row["approved"],scores=rec))
    totals={}
    for domain in [*sorted(set(r["domain"]for r in ledger)),"all"]:
        rows=[r["scores"]for r in ledger if domain=="all" or r["domain"]==domain]
        totals[domain]={a:dict(n=len(rows),**{k:sum(r[a][k]for r in rows)for k in rows[0][a]})for a in rows[0]}
        if domain=="all"or s!="software":print(s,domain,{k:v["success"]for k,v in totals[domain].items()})
    paired={}
    for arm in totals["all"]:
        delta=np.array([v["scores"]["verified"]["success"]-v["scores"][arm]["success"]for v in ledger])
        means=np.random.default_rng(864).choice(delta,(5000,len(delta))).mean(1)
        paired[arm]=dict(delta=float(delta.mean()),ci=np.quantile(means,[.025,.975]).tolist())
    passed=paired["frozen"]["ci"][0]>0 and all(g["verified"]["success"]>=g["frozen"]["success"]for g in totals.values())and totals["all"]["verified"]["guard"]<=totals["all"]["frozen"]["guard"]
    print(s,len(excluded),passed,totals["all"]["verified"],paired)
    seal(D/(s+".json"),dict(totals=totals,ledger=ledger,excluded=excluded,paired=paired,passed=bool(passed),lock=sha(D/(s+"-lock.json"))))
if __name__=="__main__":
    p=design()
    if sys.argv[1]=="run":run(p)
    for s in STAGES:grade(p,s)
