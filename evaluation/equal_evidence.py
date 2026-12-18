"""Compare equal observation budgets. Disjoint first states and test-world seeds."""
from evaluation.lifetime import scenario,KINDS,read,sha,key,require,P,D,HOME,seal,codes,secrets,sys,np,bits,Evidence
from sklearn.ensemble import ExtraTreesClassifier
from scipy.linalg import hadamard
R=D/"matched"
F=P/"matched"
def design():
    hashes=[sha(p)for p in [__file__,HOME/"discovery/law_memory.py",HOME/"evaluation/long_induction.py",HOME/"evaluation/recurrent_time.py"]]
    if not (R/"spec.json").exists():
        seal(R/"spec.json",dict(files=hashes,jobs=[[k,secrets.randbits(51)]for k in KINDS+["multiplex","threshold","triples"]for _ in range(12)],
        primary="512-step intact trajectories, no feedback, aggregate by world. 256 observations per arm."))
    p=read(R/"spec.json")
    require(p["files"]==hashes,"changed")
    return p

def world(k,seed):
    rng=np.random.default_rng(seed^671)
    x,_,grid,step=scenario(k if k in KINDS else KINDS[0],seed)
    if k not in KINDS:
        a,b,c=np.array([rng.choice(12,3,replace=False)for _ in range(8)]).T
        w=rng.normal(size=(12,8))
        def step(v):
            if k=="multiplex":return np.where(v[:,a]>0,v[:,b],v[:,c])
            if k=="threshold":return np.where(v@w>0,1,-1)
            return v[:,a]*v[:,b]*v[:,c]
    # Two precommitted sampling strategies. Neither sees held-out controls or outcomes.
    random=bits(rng.choice(4096,256,replace=False),12)*2-1
    planned=np.stack([np.c_[hadamard(16)[:,rng.choice(np.arange(1,16),8,replace=False)]*rng.choice([-1,1],8),
                   np.tile(bits(np.array([a]),4)*2-1,(16,1))]for a in range(16)]).reshape(-1,12)
    return random,planned,grid,step

def models(x,z,q,seed):
    law=codes(Evidence(zip(x,z)).predict(q))
    tree=ExtraTreesClassifier(n_estimators=32,random_state=seed%2**32,n_jobs=1).fit(x,z)
    trees=codes(tree.predict(q))
    local=np.empty_like(q[:,:8])
    for u in np.unique(q[:,8:],axis=0):
        i=(x[:,8:]==u).all(1)
        j=(q[:,8:]==u).all(1)
        fit=np.linalg.lstsq(np.c_[x[i,:8],np.ones(sum(i))],z[i],rcond=None)[0]
        local[j]=np.where(np.c_[q[j,:8],np.ones(sum(j))]@fit>0,1,-1)
    return dict(law=law.tolist(),trees=trees.tolist(),local=codes(local).tolist())
def run(p):
    answers=[]
    for job in p["jobs"]:
        x,y,q,step=world(*job)
        answers.append({prefix+k:v for prefix,data in [("random_",x),("balanced_",y)]
                        for k,v in models(data,step(data),q,job[1]).items()})
    seal(F/"outputs.json",answers)
    seal(R/"lock.json",dict(spec=key(p),outputs=sha(F/"outputs.json")))
def grade(p):
    require(read(R/"lock.json")==dict(spec=key(p),outputs=sha(F/"outputs.json")),"lock")
    rows=[]
    for job,record in zip(p["jobs"],read(F/"outputs.json"),strict=True):
        x,y,q,step=world(*job)
        rng=np.random.default_rng(job[1]^88)
        novel=~np.isin(codes(q),codes(np.r_[x,y]))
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
    for name in sorted(set(r["family"]for r in rows))+["same","new"]:
        rr=[r for r in rows if r["family"]==name or name==("same" if r["family"] in KINDS else "new")]
        totals[name]=dict(n=len(rr)*64,unseen=sum(r["n"]for r in rr),**{m:{k:sum(r[m][k]for r in rr)for k in tables}for m in ["novel","path"]})
        print(name,totals[name]["path"])
    seal(R/"scores.json",dict(rows=rows,totals=totals))
if __name__=="__main__":
    p=design()
    run(p)
    grade(p)
