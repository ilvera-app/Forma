from evaluation.experience_unseen import sample,NEW
from discovery.parallel_worlds import ParallelWorlds
from forma.paths import *
import numpy as np,torch,time,sys,secrets
D=HOME/"results/experience/stream"
P=STATE/"experience/stream"
def plan():
    path=D/"design.json"
    hashes=[sha(p)for p in [__file__,HOME/"discovery/parallel_worlds.py",HOME/"evaluation/experience_unseen.py",
            HOME/"discovery/experience_store.py",P.parent/"partner.pt"]]
    if not path.exists():
        seal(path,dict(files=hashes,systems=[[name,secrets.randbits(51)+(1<<57)]for name in NEW for _ in range(10)],
            sizes=[32,128,512,2048],n=160,goal="Same 60 continuing contexts. Seal before scoring. Restart, isolate and check exact forecast."))
    s=read(path)
    require(s["files"]==hashes,"version")
    return s
def additional(name,i,count,t):
    # Keep the instrument map fixed. Draw disjoint batches from a prefix of one stream.
    p=np.random.default_rng(i)
    xi,ui=p.permutation(6),p.permutation(4)
    xf=p.integers(2,size=6).astype(bool)
    uf=p.integers(2,size=4).astype(bool)
    n0,n1=count
    rng=np.random.default_rng(i+t+9402)
    x=rng.integers(2,size=(512,6)).astype(bool)[n0:n1]
    e=rng.integers(2,size=(512,t,4)).astype(bool)[n0:n1]
    from evaluation.experience_unseen import transition
    z=x.copy()
    for a in e.transpose(1,0,2):z=transition(name,z,a)
    return (2.*(x[:,xi]^xf)-1,2.*(e[:,:,ui]^uf)-1),2.*(z[:,xi]^xf)-1
def forecast(m,p):
    return [((m.forecast(str(j),*sample(k,i,p["n"],12,True)[0])>0).long()@(1<<torch.arange(6))).tolist()for j,(k,i)in enumerate(p["systems"])]
def run(p):
    torch.set_num_threads(2)
    m=ParallelWorlds()
    out={}
    timing={}
    last=0
    for target in p["sizes"]:
        start=time.perf_counter()
        batch={str(j):[(*x,y)for t in range(3,7)for x,y in [additional(k,i,(last//4,target//4),t)]]for j,(k,i)in enumerate(p["systems"])}
        prepared=time.perf_counter()
        counts=m.update_many(batch)
        require(set(counts.values())=={target},"lost observations")
        trained=time.perf_counter()
        out[target]=forecast(m,p)
        m.save(P/"current.pt")
        m=ParallelWorlds.load(P/"current.pt")
        require(out[target]==forecast(m,p),"reload drift")
        timing[target]=dict(collect=prepared-start,update=trained-prepared)
        print(target,timing[target],flush=True)
        last=target
    seal(D/"lock.json",dict(version=key(p),answers=seal(P/"answers.json",out),last=sha(P/"current.pt")))
    save(D/"time.json",timing)
def grade(p):
    require(read(D/"lock.json")==dict(version=key(p),answers=sha(P/"answers.json"),last=sha(P/"current.pt")),"lock")
    answers=read(P/"answers.json")
    y=np.stack([sample(k,i,p["n"],12,True)[1]for k,i in p["systems"]])
    actual=(y>0).astype(int)@(1<<np.arange(6))
    n=p["n"]
    diff=actual[:,:n]!=actual[:,n:]
    out={}
    for t in p["sizes"]:
        hit=actual==np.array(answers[str(t)])
        out[t]=dict(exact=float(hit.mean()),both_changed=float((hit[:,:n]&hit[:,n:])[diff].mean()),
            worlds=dict(zip(NEW,hit.mean(1).reshape(len(NEW),-1).mean(1).tolist())))
        print(t,out[t]["exact"],out[t]["both_changed"])
    seal(D/"scores.json",out)
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    grade(s)
