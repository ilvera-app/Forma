"""A signed local memory prior plus a monotone action residual. Same forecast in both directions."""
from transport import *
from collections import defaultdict

def values(x,keys):
    c=lambda k:x[:,keys.index(k)].astype('d')
    prior=np.clip(observe(x,keys).astype('d'),1.e-6,1-1.e-6)
    features={}
    features['breadth']=np.log(c('path_volume'))
    features['novelty']=c('path_unfamiliar')
    cut=len(features)
    for k in ('core_hits','stem_hits','word_share','word_jac','context_share','context_jac'):
        features[k]=c(k)
    for context in ('path','core','context'):
        prior_sum=c(context+'_sim_seen')
        actual_sum=c(context+'_sim_count')
        features[context+'_association']=np.clip(logit((actual_sum+5*prior)/(prior_sum+5))-logit(prior),-3,3)
    return logit(prior),np.stack(list(features.values()),axis=1),cut,list(features)

def fit_residual(data,vec,seed,mode,portion=8):
    offset,x,bound,keys=vec
    rng=np.random.default_rng(seed)
    job,inv=np.unique(data['jobs'],return_inverse=True)
    family=job//100000
    chosen=np.zeros(len(job),bool)
    for p in np.unique(family):
        ids=np.flatnonzero(family==p)
        chosen[rng.permutation(ids)[:max(1,int(len(ids)*portion/8))]]=True
    w=data['w']*np.clip(rng.exponential(1.,len(job)),.25,3.)[inv]
    k=chosen[inv]
    index=data['index'][k]
    weight=w[k].astype('d')
    weight/=weight.sum()
    y=data['y'][index].astype('d')
    pair=data['pairs']
    pair=pair[chosen[np.searchsorted(job,data['pair_jobs'])]]
    if mode=='scrambled':
        y=y[rng.permutation(len(y))]
        pair=pair.copy()
        q=rng.random(len(pair))<.5
        pair[q]=pair[q,::-1]
    if mode=='global':offset=np.full(len(offset),logit(np.clip((weight*y).sum(),1.e-6,.99)))
    a,b=pair.T
    z=x[index]
    # The comparison term is conditional on the job. The absolute term also identifies common risk shifts.
    args=(z,offset[index],y,weight,x[a]-x[b],offset[a]-offset[b],.05,.0015)
    fit=minimize(objective,np.zeros(z.shape[1]),args=args,jac=True,method='L-BFGS-B',
        bounds=[(0,4.) for _ in keys],options=dict(maxiter=120,gtol=5.e-7,ftol=1.e-11))
    if not fit.success:raise RuntimeError(fit.message)
    return dict(seed=seed,params=fit.x.tolist(),converged=bool(fit.success),loss=float(fit.fun),mode=mode,portion=portion,
                intercept=float(offset[0]) if mode=='global' else None,fields=keys,rows=len(index))

def act(models,x,keys,curves=True):
    offset,z,bound,fields=values(x,keys)
    scores={}
    for name,pool in models.items():
        w=np.array([v['params'] for v in pool])
        assert all(m['fields']==fields for m in pool)
        prior=offset if pool[0]['intercept'] is None else np.full(len(z),np.mean([m['intercept'] for m in pool]))
        vector=w.mean(0)
        severity=np.sum(z[:,:bound]*vector[:bound],axis=1)
        affinity=np.sum(z[:,bound:]*vector[bound:],axis=1)
        scores[name]=expit(prior+severity+affinity)
        if name=='anchored':
            scores['no_participant']=expit(prior+severity)
            scores['no_scope']=expit(prior+affinity)
            scores['no_active_history']=expit(prior+np.sum(z[:,:-3]*vector[:-3],axis=1))
            for j,m in enumerate(w):
                scores['member'+str(j)]=expit(prior+np.sum(z*m,axis=1))
    # No learned terms. Strong control uses both project and change context.
    scores['equal_mix']=expit(offset+z[:,0]*.5+z[:,2:8].sum(1)+z[:,8:].mean(1))
    scores['minimal_mix']=expit(offset+z[:,0]*.5+z[:,2]+z[:,5]+z[:,7])
    return scores

def train_anchor():
    t=time.perf_counter()
    d=sample_file()
    vec=values(d['x'],d['keys'])
    pools={}
    for mode in ('anchored','global','scrambled','curve1','curve2','curve4'):
        portion=int(mode[-1]) if mode.startswith('curve') else 8
        pools[mode]=[fit_residual(d,vec,s,mode,portion)for s in SEEDS]
        print(mode,round(time.perf_counter()-t,1),flush=True)
    put(D/'anchor-models.json',pools)
    return pools

def predict_anchor(project,pool):
    out=defaultdict(list)
    for fields,b,x in blocks(project):
        for start in range(0,len(x),8192):
            sub=x[start:start+8192]
            for k,v in {**controls(sub,fields),**act(pool,sub,fields)}.items():out[k].append(v)
    return {k:np.concatenate(seq)for k,seq in out.items()}

def run():
    assert __debug__
    pool=train_anchor()
    dev={}
    for p in load(D/'bundles.json')['dev']:
        arr=predict_anchor(p,pool)
        dev[p]=grade(p,arr,set(act(pool,next(blocks(p))[2][:1],next(blocks(p))[0]))|{'smoothed'})
    summary=combined(dev)
    put(D/'anchor-dev.json',dict(summary=summary,table=dev))
    for k,m in summary.items():
        print(k,*[round(m.get(t,-1),4)for t in ('attention','hit','five','investigate','brier')])
if __name__=='__main__':run()
