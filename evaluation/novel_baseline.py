"""Post-hoc control. Re-run the archived 2,048-episode neural learner on the new systems."""
from evaluation.novel_continuity import D,P,design,queries,tensors,observe,FAMILIES
from discovery.parallel_worlds import ParallelWorlds
from forma.paths import *
import numpy as np,torch,sys
R=D/"control"
G=P/"control"
def protocol():
    s=design()
    v=dict(files=[sha(__file__),sha(HOME/"discovery/parallel_worlds.py"),sha(D/"lock.json")],
        design=key(s),goal="Previously available neural learner with the full 2048 random episodes, same new systems and test queries. Retrospective.")
    seal(R/"protocol.json",v)
    return s,v
def examples(k,i,r):
    rng=np.random.default_rng(i+37145+r)
    x=rng.integers(2,size=(504,6)).astype(bool)
    a=rng.integers(2,size=(504,r,4)).astype(bool)
    x=np.concatenate([x,rng.integers(2,size=(8,6)).astype(bool)])
    a=np.concatenate([a,rng.integers(2,size=(8,r,4)).astype(bool)])
    return x*2.-1,a*2.-1,observe(k,i,x,a)
def run(s,v):
    torch.set_num_threads(3)
    m=ParallelWorlds()
    systems=s["systems"]
    data=[tensors([examples(k,i,r)for k,i in systems])for r in range(3,7)]
    for l,h in [(0,8),(8,32),(32,128),(128,512)]:
        m.update_many({str(j):[tuple(t[j,l:h]for t in row)for row in data]for j in range(len(systems))})
    answers={}
    for t in s["horizons"]:
        x,a=tuple(2.*v-1 for v in tensors([queries(i,s["n"],t)for k,i in systems]))
        answers[str(t)]=[((m.forecast(str(j),x[j],a[j])>0).long()@(1<<torch.arange(6))).tolist()for j in range(len(x))]
    seal(R/"lock.json",dict(version=key(v),answers=seal(G/"answers.json",answers)))
def grade(s,v):
    require(read(R/"lock.json")==dict(version=key(v),answers=sha(G/"answers.json")),"lock")
    answers=read(G/"answers.json")
    out={}
    for t in s["horizons"]:
        labels=np.array([k for k,i in s["systems"]])
        truth=np.stack([observe(k,i,*queries(i,s["n"],t))for k,i in s["systems"]])
        hit=np.asarray(answers[str(t)])==((truth>0).astype(int)@(1<<np.arange(6)))
        out[str(t)]=dict(total=int(hit.sum()),n=int(hit.size),worlds={k:int(hit[labels==k].sum())for k in FAMILIES})
    print(out)
    seal(R/"scores.json",out)
if __name__=="__main__":
    s,v=protocol()
    if sys.argv[1]=="run":run(s,v)
    grade(s,v)
