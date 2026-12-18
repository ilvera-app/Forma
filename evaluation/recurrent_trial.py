"""No test-case updates. Freeze the model and all arms before predicting any task."""
from .relation_trial import tasks,case,unfamiliar,DOMAINS,encode
from .consequence_trial import LIB,library
from discovery.recurrent_runtime import Recurrent,torch
from discovery.recurrent_practice import D as ROOT,P as STATE0,design
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import numpy as np,secrets,sys
D=ROOT/"benchmark"
P=STATE0/"benchmark"
STAGES=["v1","fresh","alternate","software"]

def protocol():
    # Preserve the same jobs and training hashes. Only the empty query handling changed.
    old=read(D/'protocol.json')
    require(sha(D/'protocol.json')=='076c681ce617d7ce75a3f1b413fc707a44ac0380d65d9aaf7ec1e7fcd23be99e','changed')
    for key,hash0 in read(ROOT/'design.json')['files'].items():
        src=ROOT/'order_search.original.txt' if key=='order_search' else HOME/'discovery'/(key+'.py')
        require(sha(src)==hash0,'training version')
    paths=["discovery/"+v+".py" for v in ("recurrent_map","recurrent_runtime","recurrent_practice","order_search",
        "relation_bank","relation_model","relation_learn","concept_policy","concept_joint")]
    paths+=["evaluation/"+v+".py"for v in ["shared_world","relation_trial","consequence_trial","recurrent_trial"]]
    files={f:sha(HOME/f)for f in paths}
    files.update({str(f.relative_to(HOME)):sha(f)for f in [ROOT/"training.json",STATE0/"active-4.pt",
        STATE/"relations/stage-16.pt",STATE/"neural_core/joint-2200.pt"]})
    path=D/'revision.json'
    seal(path,old|dict(files=files,revision='Empty residual query fix before first predictions',original=sha(D/'protocol.json')))
    p=read(path)
    require(p["files"]==files and p["numpy"]==np.__version__,"changed")
    return p

def jobs(p,s):return tasks("v1")if s=="v1"else p["jobs"][s]
def make(s,j):
    return {"v1":case,"fresh":case,"alternate":unfamiliar,"software":library}[s](*j)

def setup():
    global agent
    torch.set_num_threads(1)
    agent=Recurrent(True)
def worker(arg):
    s,chunk=arg
    data=[]
    for j in chunk:
        packet=make(s,j)
        data.append(None if packet is None else packet[0])
    rows=[v for v in data if v is not None]
    if not rows:return [None]*len(chunk)
    values,support=agent.batch(*map(np.stack,zip(*rows)))
    records=iter([dict(pred={k:encode(a.argmax(),v)for k,(a,v)in row.items()},support=float(weights.mean()))for row,weights in zip(values,support)])
    return [next(records)if row is not None else None for row in data]

def run(p):
    with ProcessPoolExecutor(5,initializer=setup)as pool:
        for s in STAGES:
            tasks0=jobs(p,s)
            path=P/(s+".json")
            if not path.exists():
                chunks=[(s,tasks0[i:i+16])for i in range(0,len(tasks0),16)]
                seal(path,sum(pool.map(worker,chunks),[]))
            seal(D/(s+"-lock.json"),dict(protocol=sha(D/"revision.json"),outputs=sha(path)))
            print("locked",s,flush=True)

def grade(p,s):
    path=P/(s+".json")
    require(read(D/(s+"-lock.json"))==dict(protocol=sha(D/"revision.json"),outputs=sha(path)),"no lock")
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
        ledger.append(dict(domain=j[0],support=row["support"],scores=rec))
    totals={}
    for domain in [*sorted(set(r["domain"]for r in ledger)),"all"]:
        rows=[r["scores"]for r in ledger if domain=="all" or r["domain"]==domain]
        totals[domain]={a:dict(n=len(rows),**{k:sum(r[a][k]for r in rows)for k in rows[0][a]})for a in rows[0]}
        if domain=="all"or s!="software":print(s,domain,{k:v["success"]for k,v in totals[domain].items()})
    paired={}
    for arm in totals["all"]:
        delta=np.array([v["scores"]["active"]["success"]-v["scores"][arm]["success"]for v in ledger])
        means=np.random.default_rng(864).choice(delta,(5000,len(delta))).mean(1)
        paired[arm]=dict(delta=float(delta.mean()),ci=np.quantile(means,[.025,.975]).tolist())
    passed=paired["frozen"]["ci"][0]>0 and all(g["active"]["success"]>=g["frozen"]["success"]for g in totals.values())and totals["all"]["active"]["guard"]<=totals["all"]["frozen"]["guard"]
    improved=all(paired[k]["ci"][0]>0 for k in ("random","reset"))
    print(s,len(excluded),passed,improved,totals["all"]["active"],paired["frozen"])
    seal(D/(s+".json"),dict(totals=totals,ledger=ledger,excluded=excluded,paired=paired,passed=bool(passed),improved=bool(improved),lock=sha(D/(s+"-lock.json"))))
if __name__=="__main__":
    p=protocol()
    if sys.argv[1]=="run":run(p)
    for s in STAGES:grade(p,s)
