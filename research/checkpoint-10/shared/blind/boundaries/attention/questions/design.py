from pathlib import Path
import sys,time
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[5]/'checkpoint-08'))
from bench import np,rows,oracle,json,hashlib
from threadpoolctl import threadpool_limits

def points(d,N,rng,avoid=()):
    seen=set(avoid);out=[]
    while len(out)<N:
        a=tuple(int(rng.choice([-1,0,0,1,2])) if rng.random()<.30 else int(rng.integers(-48,49)) for _ in range(d))
        if a not in seen:out.append(a);seen.add(a)
    return np.array(out)
def library(d):
    records=list(rows('templates.jsonl'))
    return [records[i][-1] for i,k,_,_ in next(rows('manifest.json')) if k==d]
def synth(seed,rng):
    # Mutate one slot of a remembered input. Compose two mutations occasionally.
    x=seed.copy()
    for _ in range(1+int(rng.random()<.3)):
        i,j=rng.choice(len(x),2,replace=False)
        x[i]=rng.choice([x[j],-x[j],x[j]-1,x[j]+1,0,-x[i],x[i]+1,x[i]-1])
    return tuple(map(int,x))
def pool(d):
    rng=np.random.default_rng(411+d)
    x=points(d,768,rng);past=list(map(tuple,x))
    seen=set(past);extra=[];origin=[]
    while len(extra)<384:
        j=rng.integers(384)
        u=synth(x[j],rng)
        if u not in seen:
            extra.append(u);seen.add(u);origin.append(int(j))
    panel=points(d,48,rng,seen)
    return np.vstack([x,extra]),origin,panel
def tasks(d):
    X,origin,panel=pool(d)
    R=library(d)
    H=np.array([oracle(e,np.vstack([X,panel])) for e in R],np.float32)
    H=np.vstack([H,1-H])
    return X,origin,H[:,:len(X)],H[:,len(X):]
def tree(h,Y,method):
    N=len(h)
    ids=np.arange(128) if method in ('random','small') else (np.arange(768) if method=='ordinary' else np.r_[0:384,768:1152])
    H=np.ascontiguousarray(h[:,ids])
    nodes=[];agenda=[(np.full(N,1/N,'f'),[])]
    for depth in range(8):
        new=[]
        for w,seen in agenda:
            p=w@H
            if method=='random':j=depth
            else:
                if method in ('small','disagree'):score=p*(1-p)
                else:
                    # For a noisy observation its predictive variance is q(1-q).
                    # Constant factors cancel in the ranking.
                    cross=((Y.T-(w@Y)[:,None])*w)@H
                    q=.06+.88*p
                    score=(cross**2).sum(0)/(q*(1-q))
                score[seen]=-1
                j=int(score.argmax())
            nodes.append(int(ids[j]))
            for bit in (0,1):
                u=w*np.where(H[:,j]==bit,np.float32(.94),np.float32(.06))
                new.append((u/u.sum(),seen+[j]))
        agenda=new
    return nodes
methods=['random','small','disagree','ordinary','synth']
if __name__=='__main__':
    data={}
    with threadpool_limits(limits=1):
        for d in range(2,6):
            X,origin,H,Y=tasks(d)
            data[d]={}
            print(d,'rules',len(H)//2,flush=True)
            for m in methods:
                t=time.perf_counter();a=tree(H,Y,m);data[d][m]=a
                print(m,'seconds',round(time.perf_counter()-t,3),'mutations',sum(i>=768 for i in a),'first',X[a[0]].tolist(),flush=True)
    (P/'trees.json').write_text(json.dumps(data))
    for f in ['plan.md','design.py','trees.json']:
        print(f,hashlib.sha256((P/f).read_bytes()).hexdigest())
