"""Unmodified pre-training policy before and after append-only learning."""
from discovery.delta_rules import D,P
from discovery.inductive_revision import PartialMind,torch,np
from evaluation.process_decisions import make,tasks,encode,DOMAINS
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import secrets,time,sys
R=D/"general"
F=P/"general"
def init():
    global agent
    torch.set_num_threads(1)
    agent=PartialMind()
def work(arg):
    vals=[make("fresh",j)[0]for j in arg]
    x,z,r,q=map(np.stack,zip(*vals))
    return [encode(ans["decision"][0],ans["decision"][1])for ans,meta in agent.batch(x,z,r,q)]
def run(stage):
    spec=R/"protocol.json"
    files=[sha(f)for f in [__file__,HOME/"discovery/inductive_revision.py",HOME/"evaluation/process_decisions.py",
                            HOME/"evaluation/recurrent_trial.py",STATE/"induction-v1/decision-4.pt"]]
    if not spec.exists():
        seal(spec,dict(files=files,jobs=dict(v1=tasks("v1"),fresh=[[k,secrets.randbits(51)]for k in DOMAINS for _ in range(256)])))
    p=read(spec)
    require(p["files"]==files,"changed baseline")
    with ProcessPoolExecutor(4,initializer=init)as pool:
        for name,jobs in p["jobs"].items():
            start=time.perf_counter()
            out=sum(pool.map(work,[jobs[j:j+12]for j in range(0,len(jobs),12)]),[])
            sec=time.perf_counter()-start
            seal(F/f"{stage}-{name}.json",out)
            seal(R/f"{stage}-{name}.json",dict(pred=key(out),protocol=key(p)))
            print(stage,name,sec,flush=True)
def grade():
    p=read(R/"protocol.json")
    totals={}
    for name,jobs in p["jobs"].items():
        rows=read(F/f"before-{name}.json")
        for stage in ["before","after"]:
            require(read(R/f"{stage}-{name}.json")==dict(pred=key(rows),protocol=key(p))and
                    read(F/f"{stage}-{name}.json")==rows,"drift")
        correct=guard=both=temporal=0
        for job,(a,codes)in zip(jobs,rows,strict=True):
            _,(target,y)=make("fresh",job)
            ok=int(y[a].all())
            correct+=ok
            guard+=int(not y[a,1])
            both+=ok*int(codes[a]==encode(0,target)[1][a])
            temporal+=ok*int(job[0]=="sequence")
        totals[name]=dict(n=len(rows),correct=correct,guard=guard,both=both,temporal=temporal)
    print(totals)
    seal(R/"scores.json",totals)
if __name__=="__main__":
    if sys.argv[1]=="grade":grade()
    else:run(sys.argv[1])
