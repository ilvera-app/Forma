from data import *
from sklearn.ensemble import ExtraTreesClassifier
import hashlib
def cache():
    with (D/'cache.pkl').open('rb') as f:return pickle.load(f)
def folds(jobs,dev):
    gs=[j[0][0] for j in jobs]
    idx={gs[i]:k for k,(_,ids) in enumerate(GroupKFold(5).split(gs,groups=gs)) for i in ids}
    def group(j):
        g=j[0][0]
        return idx.get(g,int(hashlib.sha256(g.encode()).hexdigest(),16)%5)
    for k in range(5):
        tr=[j for j in dev if group(j) not in [k,(k+1)%5]]
        val=[j for j in dev if group(j)==(k+1)%5]
        te=[j for j in jobs if group(j)==k]
        assert not {j[0][0] for j in te}&{j[0][0] for j in tr+val}
        yield k,tr,val,te
def ridge(x,y,q,a=1):
    if np.ptp(y)==0:return np.full(len(q),y[0])
    c=x.mean(axis=0);u=x-c
    w=np.linalg.solve(u.T@u+a*np.eye(u.shape[1]),u.T@(y-y.mean()))
    return (y.mean()+(q-c)@w).clip(0,1)
def tree(x,y,q):
    if np.ptp(y)==0:return np.full(len(q),y[0])
    return ExtraTreesClassifier(n_estimators=24,min_samples_leaf=2,n_jobs=1,random_state=707).fit(x,y).predict_proba(q)[:,1]
def pairs(y,ids):
    # All positive vs negative substitutions within a single call.
    d=defaultdict(lambda:[[],[]])
    for i,(b,k) in enumerate(zip(y,ids)):d[k][int(b)].append(i)
    return np.array([(a,b) for neg,pos in d.values() for a in pos for b in neg],int).reshape(-1,2)
def ranker(x,y,ids,q,base):
    ab=pairs(y,ids)
    if not len(ab):return base
    z=x[ab[:,0]]-x[ab[:,1]]
    return q@np.linalg.solve(z.T@z+np.eye(x.shape[1]),z.sum(axis=0))
def task(j,n):
    l,s,q=j
    return Task(l[0],s[0][:n],s[2][:n],q[0],q[2],True)
def choose(val,n):
    def score(a):
        err=defaultdict(list)
        for l,s,q in val:err[l[0]].append(np.mean((ridge(s[0][:n],s[2][:n],q[0],a)-q[2])**2))
        return np.mean([np.mean(v) for v in err.values()])
    return min([.01,.1,1,10,100],key=score)
def old(tr,val,n):
    # Constant support yields exactly the intercept, and zero residual in exact arithmetic.
    # Retain groups and zero rows. Solve the product regression in the smaller dual space.
    counts=Counter(j[0][0] for j in tr)
    data=[]
    for l,s,q in tr:
        x,y=s[0][:n],s[2][:n]
        if np.ptp(y)==0:continue
        z=products(x);a=np.c_[x,z];a-=a.mean(0)
        data.append((x,z,y,a.T@np.linalg.inv(np.eye(n)+a@a.T)/np.sqrt(counts[l[0]])))
    tests=[task(j,n) for j in val]
    d=300
    w=np.empty((d,0));tried=w.copy();loss=mean(losses(tests,w));steps=[]
    for _ in range(6):
        H=[]
        for x,z,y,inv in data:
            u=np.c_[x,z@w];u-=u.mean(0)
            r=y-y.mean();r-=u@np.linalg.solve(u.T@u+np.eye(u.shape[1]),u.T@r)
            H.append((inv@r)[-d:])
        h=np.array(H)
        h-=h@tried@tried.T
        _,sig,v=np.linalg.svd(h,full_matrices=False)
        if sig[0]<1e-9:break
        v=v[0]-tried@(tried.T@v[0]);v/=np.linalg.norm(v)
        tried=np.c_[tried,v];candidate=np.c_[w,v]
        new=mean(losses(tests,candidate))
        steps.append([loss,new])
        if new<.99*loss and loss>1e-12:w=candidate;loss=new
    return w,steps
def measures(pred,y,ab):
    diff=pred[ab[:,0]]-pred[ab[:,1]]
    ties=abs(diff)<1e-10
    return [float(np.mean((pred-y)**2)),float((diff>1e-10).sum()+ties.sum()/2),int(ties.sum())]
def run():
    tick=time.perf_counter();jobs,dev=cache();rows=[];history=[]
    for k,tr,val,te in folds(jobs,dev):
        for n in [8,32,128,256]:
            a=choose(tr+val,n)
            w,h=old(tr,val,n);history.append([k,n,a,w.shape[1],h])
            for l,s,q in te:
                x,z,y,i,v=[u[:n] for u in s];u,b,t,j,_=q
                ab=pairs(t,j)
                base=ridge(x,y,u)
                model=dict(linear=base,tuned=ridge(x,y,u,a),rate=np.full(len(t),y.mean()),tree=tree(x,y,u),
                           detail=ridge(np.c_[x,z],y,np.c_[u,b]),loop=predict(task((l,s,q),n),w),
                           ranker=ranker(x,y,i,u,base))
                if n==32:
                    for m,sl in [('few',slice(256,320)),('many',slice(320,384))]:
                        model[m]=ridge(s[0][sl],s[2][sl],u)
                rows.append(dict(label=l,n=n,fold=k,count=len(t),var=int(np.ptp(t)),support=int(np.ptp(y)),distinct=len(set(v)),pairs=len(ab),
                   few=len(set(s[4][256:320])),many=len(set(s[4][320:])),metrics={m:measures(p,t,ab) for m,p in model.items()}))
            print(k,n,a,w.shape[1],round(time.perf_counter()-tick,2),flush=True)
        (D/'trial.json').write_text(json.dumps(dict(history=history,rows=rows)))
if __name__=='__main__':run()

