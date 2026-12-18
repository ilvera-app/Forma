"""Seal predictions on original and fresh cases before the grader may see outputs."""
from discovery.joint_choice import *
from evaluation.process_decisions import make,tasks,encode,DOMAINS,LIB
from discovery.inductive_model import STATES
import sys
R=D/"choices"
F=P/"choices"
def design():
    path=R/"protocol.json"
    hashes=[sha(f)for f in [__file__,HOME/"discovery/joint_core.py",HOME/"discovery/joint_choice.py",D/"training.json",
                         HOME/"evaluation/process_decisions.py",HOME/"evaluation/recurrent_trial.py"]]
    if not path.exists():
        seal(path,dict(files=hashes,stages={s:[[k,secrets.randbits(51)]for k in
            (sorted(LIB)if s=="software"else DOMAINS)for _ in range(32 if s=="software"else 256)]
            for s in ["fresh","alternate","software"]},gate="positive paired lower bound vs original on fresh and alternate, no extra constraint failures, no domain regression"))
    p=read(path)
    require(p["files"]==hashes,"changed")
    return dict(v1=tasks("v1"),**p["stages"])
def work(items):
    s,jobs=items
    rows=[]
    for j in jobs:
        case=make(s,j)
        rows.append(None if case is None else case[0])
    if not any(t is not None for t in rows):return rows
    x,base,states=proposals(*map(np.stack,zip(*(t for t in rows if t is not None))))
    scores={"previous":base}
    for j in [1,4]:
        model=read(P/f"model{j}.json")
        require(key(model)==read(D/"training.json")["log"][j-1]["hash"],"checkpoint")
        scores[str(j)]=Core(model["state"]).predict(x)[0]
    it=iter([{k:encode(int(v[i].argmax()),STATES[states[i]])for k,v in scores.items()}for i in range(len(x))])
    return [next(it)if t is not None else None for t in rows]
def run(p):
    with ProcessPoolExecutor(4,initializer=start)as pool:
        for s,jobs in p.items():
            f=F/f"{s}.json"
            if not f.exists():
                outputs=sum(pool.map(work,[(s,jobs[i:i+12])for i in range(0,len(jobs),12)]),[])
                seal(f,outputs)
            seal(R/f"{s}-lock.json",dict(pred=sha(f),protocol=sha(R/"protocol.json")))
            print("sealed",s,flush=True)
def grade(p):
    ref=read(HOME/"state/process-v1/shared/v1.json")
    for s,jobs in p.items():
        f=F/f"{s}.json"
        require(read(R/f"{s}-lock.json")==dict(pred=sha(f),protocol=sha(R/"protocol.json")),"lock")
        rows=[]
        for i,(job,out)in enumerate(zip(jobs,read(f),strict=True)):
            v=make(s,job)
            if v is None:
                require(out is None,"exclusion")
                continue
            (x,z,r,q),(target,w)=v
            require(len(set(map(tuple,np.r_[x,q])))==40 and w.all(1).sum()==1,"invalid candidates")
            if s=="v1":require(out["previous"]==ref[i]["pred"]["previous"],"different baseline")
            t=dict(domain=job[0])
            for k,(a,codes)in out.items():
                ok=int(w[a].all())
                t[k]=[ok,int(not w[a,1]),ok*int(codes[a]==encode(0,target)[1][a])]
            rows.append(t)
        totals={}
        for d in sorted(set(r["domain"]for r in rows))+["all"]:
            rr=[r for r in rows if d in ("all",r["domain"])]
            totals[d]=dict(n=len(rr),**{k:np.sum([r[k]for r in rr],0).tolist()for k in ["previous","1","4"]})
        delta=np.array([r["4"][0]-r["previous"][0]for r in rows])
        ci=np.quantile(np.random.default_rng(974).choice(delta,(5000,len(rows))).mean(1),[.025,.975]).tolist()
        passed=ci[0]>0 and all(t["4"][0]>=t["previous"][0]for t in totals.values())and totals["all"]["4"][1]<=totals["all"]["previous"][1]
        seal(R/f"{s}.json",dict(totals=totals,rows=rows,ci=ci,passed=passed))
        print(s,totals["all"],ci,passed)
if __name__=="__main__":
    p=design()
    if sys.argv[1]=="run":run(p)
    grade(p)
