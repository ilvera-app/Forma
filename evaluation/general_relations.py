"""Fresh temporal worlds, including previously untested random truth tables."""
from evaluation.equal_evidence import world,KINDS,read,sha,key,require,P,D,HOME,seal,codes,secrets,sys,np,Evidence
from discovery.relation_memory import Relational
R=D/"relations"
F=P/"relations"
def design():
    hashes=[sha(p)for p in [__file__,HOME/"discovery/law_memory.py",HOME/"discovery/relation_memory.py",HOME/"evaluation/equal_evidence.py",HOME/"evaluation/long_induction.py",HOME/"evaluation/recurrent_time.py"]]
    if not (R/"spec.json").exists():
        seal(R/"spec.json",dict(files=hashes,jobs=[[k,secrets.randbits(51)]for k in KINDS+["multiplex","threshold","triples","random4","random6"]for _ in range(12)],
        primary="512-step intact trajectories at 256 observations vs equal-evidence tree mixture, 32 as a separate limited evidence check"))
    p=read(R/"spec.json")
    require(p["files"]==hashes,"changed")
    return p
def scenario(k,seed):
    x,_,grid,step=world(k,seed)
    if k.startswith("random"):
        n=int(k[-1])
        rng=np.random.default_rng(seed^881234)
        cols=np.stack([rng.choice(12,n,replace=False)for _ in range(8)])
        values=rng.choice([-1,1],(8,2**n))
        def step(v):
            index=(v[:,cols]>0)@(1<<np.arange(n))
            return values[np.arange(8),index]
    return x,grid,step
def run(p):
    answers=[]
    for job in p["jobs"]:
        x,q,step=scenario(*job)
        z=step(x)
        record={}
        for count in (32,256):
            for name,model in [("prior",Evidence),("new",Relational)]:
                record[name+str(count)]=codes(model(zip(x[:count],z[:count])).predict(q)).tolist()
        answers.append(record)
    seal(F/"out.json",answers)
    seal(R/"lock.json",dict(spec=key(p),outputs=sha(F/"out.json")))
def grade(p):
    require(read(R/"lock.json")==dict(spec=key(p),outputs=sha(F/"out.json")),"lock")
    rows=[]
    for job,record in zip(p["jobs"],read(F/"out.json"),strict=True):
        x,q,step=scenario(*job)
        rng=np.random.default_rng(job[1]^88)
        novel=~np.isin(codes(q),codes(x))
        ids=rng.choice(np.flatnonzero(novel),64,replace=False)
        truth=codes(step(q))
        events=rng.integers(8,size=(512,64))
        events[0]=ids%8
        state=ids//8
        tables={k:np.asarray(t)for k,t in record.items()}
        pred={k:state.copy()for k in record}
        alive={k:np.ones(64,bool)for k in record}
        for a in events:
            state=truth[state*8+a]
            for k,t in tables.items():
                pred[k]=t[pred[k]*8+a]
                alive[k]&=pred[k]==state
        rows.append(dict(family=job[0],n=int(sum(novel)),path={k:int(sum(v))for k,v in alive.items()},
            novel={k:int(sum(t[novel]==truth[novel]))for k,t in tables.items()}))
    totals={}
    for name in sorted(set(r["family"]for r in rows))+["same","new","all"]:
        rr=[r for r in rows if name=="all" or r["family"]==name or name==("same" if r["family"] in KINDS else "new")]
        totals[name]=dict(n=len(rr)*64,unseen=sum(r["n"]for r in rr),**{m:{k:sum(r[m][k]for r in rr)for k in tables}for m in ["novel","path"]})
        print(name,totals[name]["path"])
    seal(R/"scores.json",dict(rows=rows,totals=totals))
if __name__=="__main__":
    p=design()
    run(p)
    grade(p)
