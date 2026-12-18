"""Decompose within-change information from an additional job-level supervisory signal."""
from anchored import *
from scipy.optimize import minimize
from collections import defaultdict

def solve_energy(X,b,w,reg,low):
    w=w/np.sum(w)
    def loss(a):
        score=X@a+b
        return float(np.logaddexp(0.,-score)@w+.5*reg*a@a),reg*a-(w*expit(-score))@X
    r=minimize(loss,np.zeros(X.shape[1]),method='L-BFGS-B',jac=True,bounds=[(v,4.) for v in low],
                   options=dict(gtol=1.e-7,ftol=1.e-11,maxiter=180))
    if not r.success:raise RuntimeError('optimizer: '+r.message)
    return r.x.tolist()

def prepare():
    data=sample_file()
    base,v,k,fields=values(data['x'],data['keys'])
    job,index,count=np.unique(data['jobs'],return_index=True,return_counts=True)
    job_y=np.maximum.reduceat(data['y'][data['index']],index)
    job_x=v[data['index'][index],:k]
    assert np.array_equal(job_x.repeat(count,axis=0),v[data['index'],:k])
    pair=data['pairs']
    reverse=np.searchsorted(job,data['pair_jobs'])
    assert np.array_equal(job[reverse],data['pair_jobs'])
    return job,job_x,job_y,v[:,k:],base,pair,reverse,fields

def estimate(bundle,seed=151,fraction=8,shuffle=False):
    rng=np.random.default_rng(seed)
    job,job_x,job_y,active,base,pairs,idx,fields=bundle
    owner=job//100000
    chosen=np.zeros(len(job),bool)
    for p in np.unique(owner):
        ids=np.flatnonzero(owner==p)
        chosen[rng.permutation(ids)[:max(1,int(len(ids)*fraction/8))]]=True
    j=chosen[idx]
    left,right=pairs[j].T
    ids=idx[j]
    job_w=np.clip(rng.exponential(1.,len(job)),.25,3.)
    w=job_w[ids]
    group=owner[ids]
    w=w/np.bincount(group,weights=w)[group]
    if shuffle:
        flip=rng.random(len(left))<.5
        left[flip],right[flip]=right[flip].copy(),left[flip].copy()
    contrast=active[left]-active[right]
    prior=base[left]-base[right]
    participant=solve_energy(contrast,prior,w,.016,[0.]*6+[-2.]*3)
    scope=np.concatenate([job_x,np.eye(8)[owner]],axis=1)
    # Training project intercepts absorb different absolute failure rates. They never enter new forecasts.
    labels=job_y.copy()
    if shuffle:
        for i in np.unique(owner):
            ix=np.flatnonzero(chosen&(owner==i))
            labels[ix]=rng.permutation(labels[ix])
    signed=scope*(2*labels[:,None]-1)
    group=owner[chosen]
    weights=job_w[chosen]
    weights=weights/np.bincount(group,weights=weights)[group]
    shift=solve_energy(signed[chosen],np.zeros(len(group)),weights,.002,[0.,-2.]+[-8.]*8)
    return dict(parameters=shift[:2]+participant,fields=fields,seed=seed,portion=fraction,shuffled=shuffle,
                pairs=int(j.sum()),jobs=int(chosen.sum()))

def learn():
    data=prepare()
    return {name:[estimate(data,s,p,sh)for s in SEEDS]for name,p,sh in
            [('two',8,False),('wrong',8,True),('two1',1,False),('two2',2,False),('two4',4,False)]}

def use(models,x,keys):
    before,z,k,fields=values(x,keys)
    out={}
    for name,pool in models.items():
        w=np.array([v['parameters']for v in pool])
        assert all(v['fields']==fields for v in pool)
        mean=w.mean(0)
        severity=np.sum(z[:,:k]*mean[:k],axis=1)
        active=np.sum(z[:,k:]*mean[k:],axis=1)
        out[name]=expit(before+severity+active)
        if name=='two':
            out['drop_job']=expit(before+active)
            out['drop_link']=expit(before+severity)
            out['drop_both']=expit(before)
            out['drop_history']=expit(np.mean([-4.])*np.ones(len(z))+severity+active)
            for i,vector in enumerate(w):
                out['trial'+str(i)]=expit(before+np.sum(z*vector,axis=1))
    return out

def final_small(project):
    models=load(D/'two-models.json')
    anchors=load(D/'anchor-models.json')
    earlier=load(D/'candidate-fit.json')
    out=defaultdict(list)
    for keys,b,x in blocks(project):
        for start in range(0,len(x),8192):
            chunk=x[start:start+8192]
            results={**predict_small(earlier,chunk,keys),**act(anchors,chunk,keys),**use(models,chunk,keys)}
            for name,v in results.items():out[name].append(v)
    return {k:np.concatenate(seq)for k,seq in out.items()}

def run():
    assert __debug__
    start=time.perf_counter()
    models=learn()
    put(D/'two-models.json',models)
    print([x['parameters'] for x in models['two']][:1],flush=True)
    dev={}
    for p in load(D/'bundles.json')['dev']:
        arr=final_small(p)
        dev[p]=grade(p,arr,set(models)|{'drop_job','drop_link','drop_both','smoothed','anchored','equal_mix','minimal_mix'})
        assert dev[p]['methods']['drop_both']['pair_ties']==1.
    summary=combined(dev)
    put(D/'two-dev.json',dict(summary=summary,table=dev))
    for k,m in summary.items():
        if k.startswith(('two','trial','drop')) or k in ('wrong','equal_mix','minimal_mix','smoothed','size'):
            print(k,*[round(m.get(t,-1),4)for t in ('attention','hit','five','investigate','brier')])
    print('seconds',round(time.perf_counter()-start,1),flush=True)

if __name__=='__main__':run()
