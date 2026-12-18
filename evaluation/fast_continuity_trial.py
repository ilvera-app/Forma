"""Independent, fixed neural and adaptive-budget temporal evaluation."""
from discovery.fast_continuity import start,extend,FastContinuity
from evaluation.tensor_fit import load
from evaluation.continuity_trial import FAMILIES,train,queries,observe,model,iid,tensors
from discovery.continuity import direct
from forma.paths import *
import numpy as np,torch,sys,secrets,time,io
D=HOME/"results/continuity-v2/fast"
P=STATE/"continuity-v2/fast"
def design():
    p=D/"protocol.json"
    files=[sha(f)for f in (__file__,HOME/"evaluation/continuity_trial.py",HOME/"evaluation/bridge_data.py",
        HOME/"evaluation/experience_unseen.py",HOME/"discovery/fast_continuity.py",HOME/"discovery/harmonic_memory.py",
        HOME/"discovery/tensor_process.py",D.parent/"tensor/8.json",STATE/"experience/2400.pt")]
    if not p.exists():
        seal(p,dict(files=files,systems=[[name,(1<<61)+secrets.randbits(51)]for name in FAMILIES for _ in range(12)],
            n=64,goal="Primary counter and mixer 12 and 256 steps at 64 observed endpoints, each over 90%. Full 9 families 12-step at 64 and adaptive up to 2048."))
    s=read(p)
    require(s["files"]==files,"versions")
    return s
def run(s):
    torch.set_num_threads(3)
    shared=load(8)
    rule=model()
    outputs=[]
    for i in range(0,len(s["systems"]),12):
        systems=s["systems"][i:i+12]
        clock=time.perf_counter()
        short,long=map(tensors,zip(*(train(k,j,16,16) for k,j in systems)))
        def sensor(n,ids):
            return [tuple(t[:,:n]for t in tensors([iid(*systems[h],r)for h in ids]))for r in range(3,7)]
        random=sensor(8,range(len(systems)))
        m,evidence=start(rule,shared,short,long,random)
        early=time.perf_counter()-clock
        with torch.random.fork_rng(devices=[]):
            control=direct(rule,sensor(16,range(len(systems))))
        def code(z):return ((z>0).long()@(1<<torch.arange(6))).tolist()
        def inputs(t):return tuple(z*2-1 for z in tensors([queries(j,s["n"],t)for k,j in systems]))
        x,a=inputs(12)
        with torch.no_grad():baseline=code(control(x,a))
        first=code(m.forecast(x,a))
        long_range=code(m.forecast(*inputs(256)))
        # Unseen future inputs are for inference only. Sensor budget is already decided.
        ids=(m.mode==0).nonzero().flatten().tolist()
        tick=time.perf_counter()
        if ids:extend(m,sensor(504,ids))
        extra=time.perf_counter()-tick
        buf=io.BytesIO()
        torch.save(m.state(),buf)
        file=P/f"world-{i}.pt"
        atomic(file,buf.getvalue())
        new=FastContinuity.restore(torch.load(file,map_location="cpu",weights_only=True))
        last=code(new.forecast(x,a))
        require(last==code(m.forecast(x,a)) and all(first[j]==last[j]for j in range(len(systems))if j not in ids),"restart or forgetting")
        outputs.append(dict(mode=m.mode.tolist(),confidence=evidence.tolist(),version=sha(file),
            baseline=baseline,first=first,adaptive=last,long_range=long_range))
        save(D/f"time-{i}.json",dict(start=early,extension=extra))
        print(i,round(early,2),round(extra,2),m.mode.tolist(),flush=True)
    seal(D/"lock.json",dict(version=key(s),answers=seal(P/"answers.json",outputs)))

def grade(s):
    require(read(D/"lock.json")==dict(version=key(s),answers=sha(P/"answers.json")),"lock")
    answers=read(P/"answers.json")
    totals={}
    for i,w in enumerate(answers):
        require(w["version"]==sha(P/f"world-{i*12}.pt"),"restart checkpoint")
    for group in ("baseline","first","adaptive","long_range"):
        t=256 if group=="long_range"else 12
        y=np.stack([observe(k,j,*queries(j,s["n"],t))for k,j in s["systems"]])
        truth=(y>0).astype(int)@(1<<np.arange(6))
        hit=truth==np.concatenate([w[group]for w in answers])
        ch=truth[:,:s["n"]]!=truth[:,s["n"]:]
        pair=hit[:,:s["n"]]&hit[:,s["n"]:]
        stats=dict(n=int(hit.size),correct=int(hit.sum()),rate=float(hit.mean()),both=int(pair[ch].sum()),paired=int(ch.sum()),
            worlds=dict(zip(FAMILIES,hit.reshape(len(FAMILIES),-1).sum(1).tolist())),per_family=int(hit.size//len(FAMILIES)))
        totals[group]=stats
        print(group,stats)
    modes=np.concatenate([w["mode"]for w in answers])
    totals["cost"]=dict(systems=len(modes),stopped=int(sum(modes!=0)),mean=float(np.where(modes==0,2048,64).mean()))
    seal(D/"scores.json",totals)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":run(s)
    grade(s)
