"""Separate sensor-access protocol. One immutable owner, with forbidden points at every call."""
from .extra_sensors import owner,case,DOMAINS,pack,bank,init,ProcessPoolExecutor,np,secrets,sys
from .relation_trial import unfamiliar,tasks
from .sensing_alternate import alternate,bits
from discovery.active_sensing import explore
from forma.paths import *
D=HOME/"results/contrast-v1/adaptive"
P=STATE/"contrast-v1/adaptive"
def other(name,seed):
    visible,hidden=unfamiliar(name,seed)
    x,z,_,q=visible
    rng=np.random.default_rng(seed)
    xx=bits(rng.choice(4096,256,replace=False),12)
    zz=alternate(name,xx,None)
    for _ in range(500):
        v=zz[:,rng.permutation(8)]^rng.integers(2,size=8)
        r=np.c_[v[:,0]^(v[:,1]&v[:,2]),(v[:,3]&v[:,4])|v[:,5]].astype(int)
        ok=r.all(1)
        if ok[:32].sum()<2 or min(r[:32].sum(0))<4 or max(r[:32].sum(0))>28:continue
        pos=np.flatnonzero(ok[32:])+32
        neg=np.flatnonzero(~ok[32:])+32
        if not len(pos)or len(neg)<7:continue
        ids=rng.permutation(np.r_[rng.choice(pos),rng.choice(neg,7,replace=False)])
        xi=rng.permutation(12)
        zi=rng.permutation(8)
        break
    def readout(rows):return alternate(name,(rows[:,np.argsort(xi)]+1)//2,None)[:,zi]*2-1
    require(np.array_equal(readout(q),hidden[0])and np.array_equal(readout(x),z),"alternate world")
    return visible,readout
def worker(arg):
    mode,jobs=arg
    cases=[(other if mode=="alternate"else owner)(*j)for j in jobs]
    scores,_,_=bank(*map(np.stack,zip(*(v for v,fn in cases))))
    output=[]
    for s,(v,fn)in zip(scores,cases):
        record={"base":[int(s.argmax()),0]}
        for k,r,limit in [("early",False,192),("active",False,384),("random",True,384)]:
            forbidden=set(pack(np.vstack([v[0],v[3]])))
            seen=set()
            def ask(actions):
                ids=set(pack(actions))
                require(np.isin(actions,[-1,1]).all()and len(ids)==len(actions)and not ids&(forbidden|seen),"invalid request")
                seen.update(ids)
                require(len(seen)<=limit,"budget")
                return fn(actions)
            a,count=explore(*v,s,ask,random=r,limit=limit)
            require(count==len(seen),"accounting")
            record[k]=[a,count]
        output.append(record)
    return output
def protocol():
    path=D/"design.json"
    files=[sha(v)for v in [__file__,HOME/"evaluation/extra_sensors.py",HOME/"evaluation/sensing_alternate.py",HOME/"discovery/active_sensing.py",HOME/"discovery/sensing.py"]]
    if not path.exists():
        seal(path,dict(files=files,jobs=dict(original=tasks("v1"),**{s:[[k,secrets.randbits(51)]for k in DOMAINS for j in range(256)]for s in ["fresh","alternate"]}),
            metric="unofficial effect-only sensing with optional stopping at 0/96/192/384. Exclude every original demonstration and query."))
    p=read(path)
    require(p["files"]==files,"changed")
    return p
def run(p):
    with ProcessPoolExecutor(4,initializer=init)as pool:
        for mode,jobs in p["jobs"].items():
            f=P/f"{mode}.json"
            if not f.exists():seal(f,sum(pool.map(worker,[(mode,jobs[t:t+12])for t in range(0,len(jobs),12)]),[]))
            seal(D/f"{mode}.json",dict(spec=key(p),pred=sha(f)))
            print("sealed",mode,flush=True)
def grade(p):
    totals={}
    for mode,jobs in p["jobs"].items():
        f=P/f"{mode}.json"
        require(read(D/f"{mode}.json")==dict(spec=key(p),pred=sha(f)),"lock")
        rows=[]
        for job,out in zip(jobs,read(f),strict=True):
            _,(_,w)=(unfamiliar if mode=="alternate"else case)(*job)
            rows.append(dict(domain=job[0],**{k:[int(w[a].all()),n]for k,(a,n)in out.items()}))
        result={d:{k:np.sum([r[k]for r in rows if d in ("all",r["domain"])],0).tolist()for k in out}for d in [*DOMAINS,"all"]}
        print(mode,result["all"],result["sequence"])
        totals[mode]=dict(rows=rows,totals=result)
    seal(D/"scores.json",totals)
if __name__=="__main__":
    p=protocol()
    if sys.argv[1]=="run":run(p)
    grade(p)
