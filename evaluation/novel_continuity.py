"""Independent, different underlying laws in every context. Only final consequences are observable."""
from evaluation.continuity_trial import queries,model,tensors
from evaluation.tensor_fit import load
from discovery.active_continuity import Memory,fit_memory
from forma.paths import *
import numpy as np,torch,secrets,time,sys
D=HOME/"results/continuity-v2/novel"
P=STATE/"continuity-v2/novel"

FAMILIES=("variable","split","affine","conditional")
def observe(k,i,x,a):
    # Hidden rules vary across environments, separately from sensor order and polarity.
    rng=np.random.default_rng(i)
    ix,ia=rng.permutation(6),rng.permutation(4)
    fx,fa=rng.integers(2,size=6).astype(bool),rng.integers(2,size=4).astype(bool)
    z=(x^fx)[:,np.argsort(ix)]
    u=(a^fa)[:,:,np.argsort(ia)]
    if k in ("variable","split"):
        d=6 if k=="variable"else 3
        pieces=[]
        for start in range(0,6,d):
            sign=2*rng.integers(2,size=4)-1
            w=rng.integers(1,d,size=4)*sign
            drift=int(rng.choice([-2,-1,1,2]))
            v=z[:,start:start+d]@(1<<np.arange(d))
            for e in u.transpose(1,0,2):v=(v+e@w+drift)%(2**d)
            pieces.append(((v[:,None]>>np.arange(d))&1)>0)
        z=np.concatenate(pieces,axis=1)
    else:
        mask=rng.integers(2,size=6).astype(bool)
        order=rng.permutation(6)
        action=rng.permutation(6)[:4]
        wires=rng.permutation(6)
        second=rng.permutation(6)
        for e in u.transpose(1,0,2):
            if k=="affine":
                z=z[:,order]
                z[:,wires[:2]]^=z[:,wires[2:4]]
            elif k=="conditional":
                z=np.where(e[:,0:1],z[:,order],z[:,second])
            else:raise KeyError(k)
            z[:,action]^=e
            z^=mask
    return (z[:,ix]^fx)*2.-1

def design():
    path=D/"design.json"
    hashes={str(q):sha(HOME/q)for q in ("evaluation/novel_continuity.py","evaluation/bridge_data.py",
        "evaluation/experience_unseen.py","discovery/active_continuity.py","discovery/spectral_encoding.py",
        "discovery/pooled_endpoints.py","discovery/tensor_process.py","discovery/continuity.py","discovery/endpoint_bridge.py",
        "discovery/phase_consistency.py","state/experience/2400.pt","state/continuity-v2/tensor/8.pt")}
    if not path.exists():
        systems=[[name,(1<<58)+(1<<57)+secrets.randbits(51)]for name in FAMILIES for _ in range(12)]
        secrets.SystemRandom().shuffle(systems)
        seal(path,dict(files=hashes,systems=systems,n=64,horizons=[1,12,256],
           goal="Require over 90% exact at both 12 and 256 steps on every family. Report costs and failures. No changes to the learner."))
    s=read(path)
    require(s["files"]==hashes,"versions")
    return s

def episode(k,i,r,lo,hi):
    rng=np.random.default_rng(i+37145+r)
    x=rng.integers(2,size=(504,6)).astype(bool)[lo:hi]
    a=rng.integers(2,size=(504,r,4)).astype(bool)[lo:hi]
    # Some sustained actions broaden the coverage of reachable states.
    repeated=(np.arange(lo,hi)%8<6) & (np.arange(lo,hi)<24) & (r>=5)
    a[repeated]=a[repeated,:1]
    return 2.*x-1,2.*a-1,observe(k,i,x,a)

def matched(k,i,extra):
    tail=np.random.default_rng(i+931).integers(2,size=(1,3,4)).astype(bool)
    rng=np.random.default_rng(i+755+int(extra))
    def batch(n,long):
        x=rng.integers(2,size=(n,6)).astype(bool)
        a=np.repeat(tail,n,0)
        if long:a=np.concatenate([rng.integers(2,size=(n,1,4)).astype(bool),a],1)
        return 2.*x-1,2.*a-1,observe(k,i,x,a)
    return batch(496 if extra else 16,False),batch(752 if extra else 16,True)

def run(s):
    torch.set_num_threads(3)
    shared=load(8)
    rule=model()
    outputs=[]
    for j in range(0,len(s["systems"]),12):
        systems=s["systems"][j:j+12]
        count=np.zeros(len(systems),int)
        def sensor(ids,l,h):
            count[ids.numpy()]+=4*(h-l)
            return [tensors([episode(*systems[i],r,l,h)for i in ids])for r in range(3,7)]
        def links(ids,extra):
            count[ids.numpy()]+=1248 if extra else 32
            return tuple(map(tensors,zip(*(matched(*systems[i],extra)for i in ids))))
        start=time.perf_counter()
        m,log=fit_memory(rule,shared,len(systems),sensor,links)
        duration=time.perf_counter()-start
        require(np.array_equal(m.spent.numpy(),count)and set(count)<={64,128,2048},"budget")
        file=P/f"world-{j}.pt"
        m.save(file)
        again=Memory.load(file)
        predictions={}
        times={}
        for t in s["horizons"]:
            x,a=tuple(2.*v-1 for v in tensors([queries(i,s["n"],t)for k,i in systems]))
            tick=time.perf_counter()
            result=again.forecast(x,a)
            times[t]=time.perf_counter()-tick
            if t==12:require(torch.equal(m.forecast(x,a),result),"restart")
            predictions[str(t)]=((result>0).long()@(1<<torch.arange(6))).tolist()
        outputs.append(dict(used=count.tolist(),log=log,model=sha(file),pred=predictions))
        save(D/f"time-{j}.json",dict(learn=duration,forecast=times))
        print(j,count.tolist(),round(duration,1),flush=True)
    seal(D/"lock.json",dict(version=key(s),answers=seal(P/"answers.json",outputs)))

def grade(s):
    require(read(D/"lock.json")==dict(version=key(s),answers=sha(P/"answers.json")),"lock")
    output=read(P/"answers.json")
    for j,row in enumerate(output):require(sha(P/f"world-{j*12}.pt")==row["model"],"checkpoint")
    cost=np.concatenate([r["used"]for r in output])
    labels=np.array([k for k,i in s["systems"]])
    report={}
    for t in s["horizons"]:
        y=np.stack([observe(k,i,*queries(i,s["n"],t)) for k,i in s["systems"]])
        truth=(y>0).astype(int)@(1<<np.arange(6))
        hit=truth==np.concatenate([w["pred"][str(t)] for w in output])
        ch=truth[:,:s["n"]]!=truth[:,s["n"]:]
        pair=hit[:,:s["n"]]&hit[:,s["n"]:]
        groups={}
        for name in FAMILIES:
            mask=labels==name
            groups[name]=dict(correct=int(hit[mask].sum()),n=int(hit[mask].size),episodes=cost[mask].tolist(),
                by_context=hit[mask].sum(1).tolist(),median=float(np.median(cost[mask])),both=int(pair[mask][ch[mask]].sum()),changed=int(ch[mask].sum()))
        report[str(t)]=dict(total=int(hit.sum()),n=int(hit.size),rate=float(hit.mean()),both=int(pair[ch].sum()),
            changed=int(ch.sum()),mean_cost=float(cost.mean()),worlds=groups)
        print(t,hit.mean(),{k:v["correct"] for k,v in groups.items()})
    seal(D/"scores.json",report)

if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":run(s)
    grade(s)
