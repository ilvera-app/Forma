"""Frozen predictions first. Unassisted and explicitly assisted trajectory checks."""
from discovery.path_value import *
from evaluation.long_induction import scenario,KINDS
import sys
R=D/"roll"
B=HOME/"results/induction-v1/horizon"
old=STATE/"induction-v1/horizon/predictions.json"
def design():
    hashes=[sha(p)for p in [__file__,old,D/"training.json",HOME/"evaluation/long_induction.py",HOME/"discovery/path_value.py",HOME/"evaluation/recurrent_time.py"]]
    if not (R/"spec.json").exists():
        seal(R/"spec.json",dict(files=hashes,original=read(B/"design.json")["jobs"],
             fresh=[[k,secrets.randbits(51)]for k in KINDS for _ in range(16)],
             primary="unassisted exact paths; 64 trials per world; 128 replay and 512 fresh"))
    spec=read(R/"spec.json")
    require(spec["files"]==hashes,"changed")
    return spec

def predict(spec,group):
    nets=dict(retained=restore(),matched=restore("one",1),single4=restore("one"),student4=restore("through"))
    out=[]
    for i,job in enumerate(spec[group]):
        x,z,grid,_=scenario(*job)
        ev=np.c_[codes(x[:,:8]),codes(x[:,8:]),codes(z)]
        m={k:compile_model(net,np.arange(16),ev)[:,codes(grid[:8,8:])]for k,net in nets.items()}
        out.append({k:codes(mu).flatten().tolist()for k,mu in m.items()})
        out[-1]["confidence"]=np.rint(np.abs(m["retained"]).min(-1).flatten()*1000).astype(int).tolist()
    f=P/f"{group}-roll.json"
    seal(f,out)
    seal(R/f"{group}-lock.json",dict(spec=key(spec),pred=sha(f)))

def grade(spec,group):
    f=P/f"{group}-roll.json"
    require(read(R/f"{group}-lock.json")==dict(spec=key(spec),pred=sha(f)),"freeze")
    prior=read(old)
    rows=[]
    for j,(job,record)in enumerate(zip(spec[group],read(f),strict=True)):
        x,z,grid,step=scenario(*job)
        truthmap=codes(step(grid))
        rng=np.random.default_rng(job[1]^7528)
        ids=rng.choice(np.flatnonzero(~(grid[:,None,:]==x[None,:,:]).all(-1).any(1)),64,replace=False)
        events=rng.integers(8,size=(128 if group=="original" else 512,64))
        events[0]=ids%8
        truth=ids//8
        conf=np.array(record.pop("confidence"))
        if group=="original":record["previous"]=prior[j]["decision"]
        tables={k:np.asarray(t)for k,t in record.items()}
        for name in ["periodic","uncertain","each"]:tables[name]=tables["retained"]
        states={k:truth.copy()for k in tables}
        alive={k:np.ones(64,bool)for k in tables}
        used=np.zeros(64,int)
        for t,a in enumerate(events):
            future=truthmap[truth*8+a]
            if t%16==0:used[:]=0
            for k,table in tables.items():
                s=states[k]
                if k=="each" or (k=="periodic"and t%16==15):s=truth
                if k=="uncertain":
                    check=(used==0)&((conf[8*s+a]<350)|(t%16==15))
                    used+=check
                    s=np.where(check,truth,s)
                states[k]=table[s*8+a]
                alive[k]&=states[k]==future
            truth=future
            if (t+1)&t==0:
                rows.append(dict(world=j,family=job[0],h=t+1,end={k:int(sum(v==truth))for k,v in states.items()},
                                 path={k:int(sum(v))for k,v in alive.items()}))
    totals={}
    for h in sorted({r["h"]for r in rows}):
        rr=[r for r in rows if r["h"]==h]
        total={m:{k:sum(r[m][k]for r in rr)for k in tables}for m in ["end","path"]}
        if group=="original":
            ref=read(B/"scores.json")["totals"][f"all/{h}"]
            for field,metric in [("end","endpoint"),("path","path")]:require(total[field]["previous"]==ref[metric]["decision"],"replay")
        totals[str(h)]=total
        if h in [1,128,512]:print(group,h,total)
    seal(R/f"{group}.json",dict(n=len(spec[group])*64,rows=rows,totals=totals))

if __name__=="__main__":
    torch.set_num_threads(1)
    spec=design()
    for g in ["original","fresh"]:predict(spec,g)
    for g in ["original","fresh"]:grade(spec,g)
