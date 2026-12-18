"""One-pass control. Cache only the 32-example support for proposal and validation."""
from software import *
def once(tasks):
    counts=defaultdict(int)
    for t in tasks:counts[t.group]+=1
    H=np.array([solve(np.c_[t.a,t.z],t.y,t.binary)[-t.z.shape[1]:]/np.sqrt(counts[t.group]) for t in tasks])
    return np.linalg.svd(H,full_matrices=False)[2][:6].T
def control(tasks,judge):
    v=once(tasks);w=v[:,:0]
    old=mean(losses(judge,w));ids=[]
    for i in range(v.shape[1]):
        trial=np.c_[w,v[:,i]];new=mean(losses(judge,trial))
        if new<old*.99 and old>1e-12:w=trial;old=new;ids.append(i)
    return w,ids
def mathcheck(matched=False):
    for seed in range(5):
        rng=np.random.default_rng(seed)
        W=np.linalg.qr(rng.normal(size=(55,3)))[0]
        if matched:rng.normal(size=(55,3))  # synthetic.py draws a second basis for the shift control
        def batch(n):
            ts=[]
            for i in range(40):
                x=rng.normal(size=(n+100,10))
                y=x@rng.normal(size=10)*.2+products(x)@W@rng.normal(size=3)
                ts.append(Task(str(i),x[:n],y[:n],x[n:],y[n:]))
            return ts
        tr=batch(100);val=batch(18);te=batch(18)
        v,ids=control(tr,val);w=learn(tr,val)[0]
        print('seed',seed,'keep',ids,'projector distance',np.linalg.norm(w@w.T-v@v.T),'one pass solved',sum(np.max(abs(predict(t,v)-t.truth))<1e-6 for t in te))
def realcheck():
    jobs=prepare();gs=[t.group for t,_ in jobs]
    indices=[idx for _,idx in GroupKFold(5).split(gs,groups=gs)]
    baseline=json.loads((D/'software.json').read_text())['records']
    lookup={tuple(r['site']):r['results'] for r in baseline}
    by=defaultdict(list);constant=variable=0;worst=[]
    for fold in range(5):
        tr=[jobs[i][0] for k,idx in enumerate(indices) if k not in [fold,(fold+1)%5] for i in idx]
        val=[jobs[i][1] for i in indices[(fold+1)%5] if jobs[i][1] is not None]
        te=[jobs[i][0] for i in indices[fold]]
        w,ids=control(tr,val)
        print('fold',fold,ids,flush=True)
        for t in te:
            old=lookup[t.label]
            constant+=int(np.ptp(t.y)==0);variable+=int(np.ptp(t.truth)>0)
            s=np.mean((predict(t,w)-t.truth)**2)
            by[t.group].append([s,old['linear'][0],old['learned'][0]])
            worst.append((old['learned'][0]-old['linear'][0],t.label,t.y.mean(),t.truth.mean(),len(t.truth),old['linear'][0],old['learned'][0]))
    print('constant support',constant,'variable test',variable)
    print('one pass, linear, loop',np.mean([np.mean(v,axis=0) for v in by.values()],axis=0))
    print('biggest drops',sorted(worst)[-3:])
if __name__=='__main__':mathcheck();realcheck()


