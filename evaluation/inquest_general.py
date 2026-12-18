"""V1 original and fresh. One frozen model, no outcome feedback."""
from discovery.contrast_policy import *
from evaluation.process_decisions import make,tasks,encode,DOMAINS
import sys
from discovery.spectrum import Spectrum
D=HOME/"results/inquest-v1"
P=STATE/"inquest-v1"
def init():
    global agent
    torch.set_num_threads(1)
    agent=Spectrum()
def design():
    path=D/"bench.json"
    files=[sha(q)for q in [__file__,HOME/"discovery/spectrum.py",STATE/"induction-v1/decision-4.pt",HOME/"evaluation/shared_world.py"]]
    if not path.exists():
        seal(path,dict(files=files,jobs={"original":tasks("v1"),"fresh":[[k,secrets.randbits(51)]for k in DOMAINS for _ in range(256)]},goal="halve original 261 errors, max 130"))
    p=read(path)
    require(p["files"]==files,"versions")
    return p
def work(jobs):
    x,z,r,q=map(np.stack,zip(*(make("fresh",j)[0]for j in jobs)))
    arms=agent.compare(x,z,r,q)
    return [{k:encode(*v[i])for k,v in arms.items()}for i in range(len(x))]
def run(p):
    with ProcessPoolExecutor(4,initializer=init)as pool:
        for name,jobs in p["jobs"].items():
            answers=sum(pool.map(work,[jobs[j:j+12]for j in range(0,len(jobs),12)]),[])
            seal(P/f"{name}.json",answers)
            seal(D/f"{name}-lock.json",dict(protocol=key(p),output=key(answers)))
def grade(p):
    reference=read(STATE/"delta-v1/general/before-v1.json")
    summary={}
    for name,jobs in p["jobs"].items():
        rows=[]
        answers=read(P/f"{name}.json")
        require(read(D/f"{name}-lock.json")==dict(protocol=key(p),output=key(answers)),"locked")
        for i,(job,out)in enumerate(zip(jobs,answers,strict=True)):
            if name=="original":require(out["previous"]==reference[i],"baseline mismatch")
            _,(target,y)=make("fresh",job)
            r=dict(domain=job[0])
            for k,(a,codes)in out.items():
                ok=int(y[a].all())
                r[k]=[ok,int(not y[a,1]),ok*int(codes[a]==encode(0,target)[1][a])]
            rows.append(r)
        totals={d:{k:np.sum([r[k]for r in rows if d in ("all",r["domain"])],0).tolist()for k in out}for d in [*DOMAINS,"all"]}
        print(name,totals["all"],totals["sequence"])
        summary[name]=dict(rows=rows,totals=totals)
    seal(D/"scores.json",summary)
if __name__=="__main__":
    p=design()
    if sys.argv[1]=="run":run(p)
    grade(p)
