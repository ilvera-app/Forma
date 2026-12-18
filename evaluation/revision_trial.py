"""Fixed, hash-locked primary comparison with disjoint additional draws."""
from forma.paths import *
from discovery.inductive_revision import PartialMind as Mind,torch,np
from discovery.recurrent_candidate import Verified
from discovery.diverse_training import D as ROOT,P as STATE0,design as practice
from .recurrent_trial import make,DOMAINS,encode,LIB
from .relation_trial import tasks
from concurrent.futures import ProcessPoolExecutor
import secrets,sys
D=ROOT/"revision"
P=STATE0/"revision"
STAGES=["v1","fresh","alternate","software"]

def design():
    practice()
    files={f:sha(HOME/f)for f in ["discovery/inductive_runtime.py","evaluation/revision_trial.py","discovery/inductive_revision.py","discovery/partial_order.py",
        "evaluation/recurrent_trial.py","evaluation/relation_trial.py","evaluation/shared_world.py",
        "evaluation/consequence_trial.py","results/induction-v1/protocol.json","discovery/recurrent_candidate.py",
        "discovery/recurrent_verify.py","state/recurrent-v1/active-4.pt"]}
    path=D/"design.json"
    if not path.exists():
        seal(path,dict(files=files,numpy=np.__version__,jobs={s:[[k,secrets.randbits(51)]for k in
            (sorted(LIB)if s=="software"else DOMAINS)for _ in range(32 if s=="software"else 256)]for s in STAGES[1:]},
            criterion="Partial observation extension after first results. Same decision checkpoint, no weight changes. More than 75% requires at least 961 original successes. Compare against conservative order search. Require paired lower bound positive, no domain declines and no extra guard failures on both fresh and alternate suites. Incremental learning requires positive lower bounds vs initialization, equal-budget narrow and effect-only controls on both fresh suites."))
    p=read(path)
    require(p["files"]==files and p["numpy"]==np.__version__,"changed")
    return p

def jobs(p,s):return tasks("v1")if s=="v1"else p["jobs"][s]
def init():
    global agent,prev
    torch.set_num_threads(1)
    agent=Mind(True)
    prev=Verified()
def work(arg):
    s,chunk=arg
    data=[]
    for j in chunk:
        packet=make(s,j)
        data.append(None if packet is None else packet[0])
    rows=[v for v in data if v is not None]
    if not rows:return [None]*len(chunk)
    values=list(map(np.stack,zip(*rows)))
    records=[]
    for (row,flag),(prior,_)in zip(agent.batch(*values),prev.predict(*values),strict=True):
        pred={k:encode(i,v)for k,(i,v,_)in row.items()}
        a,v=prior["verified"]
        pred["previous"]=encode(a.argmax(),v)
        records.append(dict(pred=pred,flag=flag))
    it=iter(records)
    return [next(it)if row is not None else None for row in data]

def pin():
    seal(D/"pin.json",dict(protocol=sha(D/"design.json"),training=sha(ROOT/"training.json"),
        rounds=[sha(ROOT/f"round-{i}.json")for i in range(1,5)]))
def run(p):
    pin()
    with ProcessPoolExecutor(5,initializer=init)as pool:
        for s in STAGES:
            tasks0=jobs(p,s)
            path=P/(s+".json")
            if not path.exists():
                chunks=[(s,tasks0[i:i+12])for i in range(0,len(tasks0),12)]
                seal(path,sum(pool.map(work,chunks),[]))
            seal(D/(s+"-lock.json"),dict(protocol=sha(D/"pin.json"),outputs=sha(path)))
            print("locked",s,flush=True)

def grade(p,s):
    pin()
    path=P/(s+".json")
    require(read(D/(s+"-lock.json"))==dict(protocol=sha(D/"pin.json"),outputs=sha(path)),"no lock")
    records=read(path)
    ledger=[]
    excluded=[]
    if s=="v1":
        previous=read(STATE/"recurrent-v1/confirm/v1.json")
        prerevision=read(STATE0/"trial/v1.json")
    for t,(j,row)in enumerate(zip(jobs(p,s),records,strict=True)):
        v=make(s,j)
        if v is None:
            require(row is None,"exclusion")
            excluded.append(j)
            continue
        (x,z,r,q),(target,w)=v
        require(len(set(map(tuple,np.r_[x,q])))==40 and w.all(1).sum()==1,"invalid candidates")
        if s=="v1":require(row["pred"]["previous"]==previous[t]["pred"]["verified"],"baseline mismatch")
        if s=="v1":require(row["pred"]["unrevised"]==prerevision[t]["pred"]["decision"],"first candidate mismatch")
        rec={}
        for arm,(a,codes)in row["pred"].items():
            require(0<=a<8 and len(codes)==8,"invalid")
            exact=(np.asarray(codes)==encode(0,target)[1])
            ok=int(w[a].all())
            rec[arm]=dict(success=ok,guard=int(not w[a,1]),both=ok*int(exact[a]),effects=int(exact.sum()))
        ledger.append(dict(domain=j[0],flag=row["flag"],scores=rec))
    totals={}
    for domain in [*sorted(set(r["domain"]for r in ledger)),"all"]:
        rows=[r["scores"]for r in ledger if domain=="all" or r["domain"]==domain]
        totals[domain]={a:dict(n=len(rows),**{k:sum(r[a][k]for r in rows)for k in rows[0][a]})for a in rows[0]}
        if domain=="all"or s!="software":print(s,domain,{k:v["success"]for k,v in totals[domain].items()})
    paired={}
    for arm in totals["all"]:
        delta=np.array([v["scores"]["decision"]["success"]-v["scores"][arm]["success"]for v in ledger])
        means=np.random.default_rng(864).choice(delta,(5000,len(delta))).mean(1)
        paired[arm]=dict(delta=float(delta.mean()),ci=np.quantile(means,[.025,.975]).tolist())
    passed=paired["previous"]["ci"][0]>0 and all(g["decision"]["success"]>=g["previous"]["success"]for g in totals.values())and totals["all"]["decision"]["guard"]<=totals["all"]["previous"]["guard"]
    improved=all(paired[k]["ci"][0]>0 for k in ("initial","state","narrow"))
    print(s,len(excluded),passed,improved,totals["all"]["decision"],paired["previous"])
    seal(D/(s+".json"),dict(totals=totals,ledger=ledger,excluded=excluded,paired=paired,passed=bool(passed),improved=bool(improved),lock=sha(D/(s+"-lock.json"))))
if __name__=="__main__":
    p=design()
    if sys.argv[1]=="run":run(p)
    if sys.argv[1]!="design":
        for s in STAGES:grade(p,s)
