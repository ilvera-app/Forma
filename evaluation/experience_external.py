"""Independent measurement transfer. No benchmark queries can be observed."""
from .active_sensing import owner,other,case,unfamiliar,bits,DOMAINS
from .consequence_trial import library,LIB
from .batch_experience import restore
from .experience_confirm import restore_partner
from discovery.neighbor_runtime import experiments,ids,fast,gather,torch,np
from discovery.sensing import interpolate
from forma.paths import *
import secrets,sys
D=HOME/"results/experience/external"
P=STATE/"experience/external"

def numpy_world(name,seed):
    generated=library(name,seed)
    if generated is None:return None
    visible,hidden=generated
    rng=np.random.default_rng(seed)
    xx=bits(rng.choice(4096,512,replace=False),12)
    def readouts(x):
        a,b=(x.reshape(-1,2,6)@(1<<np.arange(6))).astype("uint8").T
        with np.errstate(all="ignore"):v=LIB[name](a,b)
        return bits(v.astype(int),8)
    z=readouts(xx)
    for _ in range(500):
        r=((2*z-1)@rng.normal(size=(8,2))>0).astype(int)
        ok=r.all(1)
        if ok[:32].sum()<2 or min(r[:32].sum(0))<1 or max(r[:32].sum(0))>31:continue
        pos=np.flatnonzero(ok[32:])+32
        neg=np.flatnonzero(~ok[32:])+32
        if not len(pos)or len(neg)<7:continue
        rng.permutation(np.r_[rng.choice(pos),rng.choice(neg,7,replace=False)])
        xi,zi=rng.permutation(12),rng.permutation(8)
        break
    def readout(x):
        return readouts((x[:,np.argsort(xi)]+1)//2)[:,zi]*2-1
    require(np.array_equal(readout(visible[0]),visible[1])and np.array_equal(readout(visible[3]),hidden[0]),"inconsistent owner")
    return visible,readout

def plan():
    f=D/"protocol.json"
    files=[sha(q)for q in [__file__,P.parent/"partner.pt",P.parent/"nearby.pt",HOME/"discovery/neighbor_runtime.py",
        HOME/"evaluation/extra_sensors.py",HOME/"evaluation/active_sensing.py",HOME/"evaluation/consequence_trial.py"]]
    if not f.exists():
        seal(f,dict(files=files,jobs=dict(**{name:[[k,secrets.randbits(51)+(1<<57)]for k in DOMAINS for _ in range(256)]
            for name in ("fresh","alternate")},operations=[[k,secrets.randbits(51)+(1<<57)]for k in sorted(LIB)for _ in range(32)]),
            goal="Independent replication of 512 extra measurements. Unchanged 32 judgments. Compare neural vs mean, earlier interpolation and frozen model."))
    s=read(f)
    require(s["files"]==files,"version")
    return s
def collect(tag,job):
    data={"fresh":owner,"alternate":other,"operations":numpy_world}[tag](*job)
    if data is None:return
    (x,z,r,q),fn=data
    rows=experiments(x,q)
    require(len(set(ids(rows)))==512 and not set(ids(rows)).intersection(ids(np.vstack([x,q]))),"forbidden")
    return x,z,r,q,np.vstack([x,rows]),np.vstack([z,fn(rows)])
@torch.inference_mode()
def run(s):
    torch.set_num_threads(2)
    net=restore()
    m=restore_partner()
    output={}
    for tag,jobs in s["jobs"].items():
        out={}
        for i in range(0,len(jobs),20):
            rows=[v for j in jobs[i:i+20]if (v:=collect(tag,j))is not None]
            if not rows:continue
            x,z,r,q,X,Y=map(np.stack,zip(*rows))
            tx,tz,tr,tq=[torch.tensor(v,dtype=torch.float32)for v in [x,z,r,q]]
            first,_=gather(X,Y,q)
            near=first.mean(1).reshape(len(x),8,8)
            old=torch.tensor(np.stack([interpolate(a,b,c)for a,b,c in zip(X,Y,q)]),dtype=torch.float32)
            scores=dict(fixed=m.decide(tx,tz,tr,tq)[0],neural=m.rate(tz,tr,fast(net,X,Y,q)),
               mean=m.rate(tz,tr,torch.atanh(near.clamp(-.999,.999))*2),interpolation=m.rate(tz,tr,torch.atanh(old.clamp(-.999,.999))*2))
            for k,v in scores.items():out.setdefault(k,[]).extend(v.argmax(1).tolist())
        output[tag]=out
        print(tag,flush=True)
    seal(D/"lock.json",dict(version=key(s),answers=seal(P/"answers.json",output)))
def grade(s):
    require(read(D/"lock.json")==dict(version=key(s),answers=sha(P/"answers.json")),"lock")
    scores={}
    for tag,arms in read(P/"answers.json").items():
        fn={"fresh":case,"alternate":unfamiliar,"operations":library}[tag]
        cases=[(j[0],v[1][1])for j in s["jobs"][tag]if (v:=fn(*j))is not None]
        rows={}
        for k,options in arms.items():
            hits=[int(y[a].all())for a,(_,y)in zip(options,cases,strict=True)]
            rows[k]=dict(total=sum(hits),n=len(hits),domains={name:sum(v for (c,_),v in zip(cases,hits)if c==name)for name in set(name for name,_ in cases)})
        scores[tag]=rows
        print(tag,len(cases),{k:v["total"]for k,v in rows.items()})
    seal(D/"scores.json",scores)
if __name__=="__main__":
    s=plan()
    if sys.argv[1]=="run":run(s)
    grade(s)
