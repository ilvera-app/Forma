"""Unscored what-if on separate seeds. The additional observations are forbidden in V1 proper."""
from .shared_world import DOMAINS,bits,execute,case
from discovery.contrast_policy import init,bank
from discovery.sensing import pack,decide
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import numpy as np,secrets,sys,copy
R=HOME/"results/contrast-v1/sensors"
F=STATE/"contrast-v1/sensors"
def owner(name,seed):
    # Reconstruct the frozen world only inside the evaluator and verify that
    # directions and visible readings are identical to the existing owner.
    rng=np.random.default_rng(seed)
    xx=bits(rng.choice(4096,256,replace=False),12)
    start=copy.deepcopy(rng)
    zz=execute(name,xx,rng)
    for _ in range(500):
        v=zz[:,rng.permutation(8)]^rng.integers(2,size=8)
        r=np.c_[v[:,:3].sum(1)>=2,np.where(v[:,3]>0,v[:,4],v[:,5])].astype(int)
        ok=r.all(1)
        if ok[:32].sum()<2 or min(r[:32].sum(0))<4 or max(r[:32].sum(0))>28:continue
        pos=np.flatnonzero(ok[32:])+32
        neg=np.flatnonzero(~ok[32:])+32
        if not len(pos)or len(neg)<7:continue
        idx=rng.permutation(np.r_[rng.choice(pos),rng.choice(neg,7,replace=False)])
        xi=rng.permutation(12)
        zi=rng.permutation(8)
        break
    visible,hidden=case(name,seed)
    x,z,_,q=visible
    require(np.array_equal(xx[:32,xi]*2-1,x) and np.array_equal(zz[:32,zi]*2-1,z)
        and np.array_equal(xx[idx][:,xi]*2-1,q)and np.array_equal(zz[idx][:,zi]*2-1,hidden[0]),"world")
    forbidden=set(pack(np.vstack([x,q])))
    def readout(rows):
        ids=pack(rows)
        require(not forbidden.intersection(ids)and len(set(ids))==len(ids),"forbidden or duplicate")
        return execute(name,(rows[:,np.argsort(xi)]+1)//2,copy.deepcopy(start))[:,zi]*2-1
    return visible,readout
def worker(jobs):
    contexts=[owner(*job)for job in jobs]
    scores,_,_=bank(*map(np.stack,zip(*(v for v,fn in contexts))))
    records=[]
    for s,(v,fn)in zip(scores,contexts):
        row=dict(base=int(s.argmax()))
        for budget in [96,624]:
            for random in [True,False]:
                tag=("random" if random else "active")+str(budget)
                calls=[]
                def ask(p):
                    require(not calls and len(p)==budget,"budget")
                    calls.append(pack(p).tolist())
                    return fn(p)
                row[tag]=decide(*v,s,ask,budget,random)
                row[tag]["digest"]=key(calls)
        records.append(row)
    return records
if __name__=="__main__":
    path=R/"protocol.json"
    files=[sha(__file__),sha(HOME/"discovery/sensing.py"),sha(HOME/"evaluation/shared_world.py")]
    if not path.exists():seal(path,dict(files=files,jobs=[[k,secrets.randbits(51)]for k in DOMAINS for j in range(256)]))
    require(read(path)["files"]==files,"changed")
    jobs=read(path)["jobs"]
    if sys.argv[1]=="run":
        with ProcessPoolExecutor(4,initializer=init)as pool:outputs=sum(pool.map(worker,[jobs[i:i+10]for i in range(0,len(jobs),10)]),[])
        seal(F/"out.json",outputs)
        seal(R/"lock.json",dict(protocol=sha(path),pred=key(outputs)))
    outputs=read(F/"out.json")
    require(read(R/"lock.json")==dict(protocol=sha(path),pred=key(outputs)),"changed")
    allrows=[]
    for job,o in zip(jobs,outputs,strict=True):
        _,(z,w)=case(*job)
        row=dict(domain=job[0],base=int(w[o.pop("base")].all()))
        for k,r in o.items():
            row[k]=int(w[r["pick"]].all())
            row[k+"_alone"]=int(w[r["sense_only"]].all())
            row[k+"_effects"]=int((z==r["effect"]).all(1).sum())
        allrows.append(row)
    stats={d:{k:sum(r[k]for r in allrows if d in ("all",r["domain"]))for k in row if k!="domain"}for d in [*DOMAINS,"all"]}
    print(stats["all"],stats["sequence"])
    seal(R/"scores.json",dict(summary=stats,rows=allrows))
