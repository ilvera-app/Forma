"""Successive independent observation batches, durable evidence, sealed free predictions."""
from discovery.law_memory import Evidence
from evaluation.process_roll import scenario,KINDS,old,read,sha,key,require,P,D,HOME,seal,codes,secrets,sys,np
from evaluation.shared_world import bits
R=D/"lifetime"
F=P/"lifetime"
def design():
    hashes=[sha(p)for p in [__file__,HOME/"discovery/law_memory.py",HOME/"evaluation/long_induction.py",HOME/"evaluation/recurrent_time.py",old]]
    path=R/"protocol.json"
    if not path.exists():
        seal(path,dict(files=hashes,original=read(D/"roll/spec.json")["original"],
            fresh=[[k,secrets.randbits(51)]for k in KINDS for _ in range(16)],
            counts=[32,96,256],primary="exact unassisted 128 and 512 step paths. Extra observations are a separate learning condition."))
    p=read(path)
    require(p["files"]==hashes,"changed design")
    return p
def observations(job):
    x,z,grid,step=scenario(*job)
    rng=np.random.default_rng(job[1]^7528)
    ids=rng.choice(np.flatnonzero(~(grid[:,None,:]==x[None,:,:]).all(-1).any(1)),64,replace=False)
    pool=np.setdiff1d(np.arange(4096),codes(np.vstack([x,grid[ids]])))
    more=bits(np.random.default_rng(job[1]^892286).choice(pool,224,replace=False),12)*2-1
    return np.vstack([x,more]),grid,step,ids,rng

def check(p,j):
    file=F/f"s{j}.json"
    require(read(R/f"lock{j}.json")==dict(protocol=key(p),output=sha(file)),"changed forecasts")
    return read(file)

def run(p,j):
    prev=check(p,j-1)if j else None
    data={}
    for group in ["original","fresh"]:
        data[group]=[]
        for i,job in enumerate(p[group]):
            x,grid,step,_,_=observations(job)
            latest=x[([0]+p["counts"])[j]:p["counts"][j]]
            mem=Evidence(prev[group][i]["records"] if j else ())
            mem.add(zip(latest,step(latest)))
            require(len(mem.data)==p["counts"][j],"count")
            data[group].append(dict(records=mem.export(),pred=codes(mem.predict(grid)).tolist()))
    file=F/f"s{j}.json"
    seal(file,data)
    seal(R/f"lock{j}.json",dict(protocol=key(p),output=sha(file)))
    print("sealed",j)
def grade(p):
    banks=[check(p,j)for j in range(3)]
    before=read(old)
    for group in ["original","fresh"]:
        rows=[]
        for i,job in enumerate(p[group]):
            x,grid,step,ids,rng=observations(job)
            true=codes(step(grid))
            tables={str(n):np.array(bank[group][i]["pred"]) for n,bank in zip(p["counts"],banks)}
            hold=~np.isin(codes(grid),codes(x))
            tables["lookup"]=np.where(hold,tables["32"],true)
            if group=="original":tables["old"]=np.array(before[i]["decision"])
            events=rng.integers(8,size=(512,64))
            events[0]=ids%8
            state=ids//8
            pred={k:state.copy()for k in tables}
            alive={k:np.ones(64,bool)for k in tables}
            novel={k:int(sum(table[hold]==true[hold]))for k,table in tables.items()}
            for t,event in enumerate(events,1):
                state=true[state*8+event]
                for k,table in tables.items():
                    pred[k]=table[pred[k]*8+event]
                    alive[k]&=pred[k]==state
                if t in (1,8,32,128,512):
                    rows.append(dict(world=i,family=job[0],h=t,n=int(sum(hold)),novel=novel,
                        path={k:int(sum(v))for k,v in alive.items()},end={k:int(sum(v==state))for k,v in pred.items()}))
        totals={}
        for h in (1,8,32,128,512):
            rr=[r for r in rows if r["h"]==h]
            totals[str(h)]={m:{k:sum(r[m][k]for r in rr)for k in tables}for m in ["novel","path","end"]}
            if h in (128,512):print(group,h,totals[str(h)],sum(r["n"]for r in rr))
        seal(R/f"{group}.json",dict(rows=rows,totals=totals))
if __name__=="__main__":
    p=design()
    if sys.argv[1]=="grade":grade(p)
    else:run(p,int(sys.argv[1]))
