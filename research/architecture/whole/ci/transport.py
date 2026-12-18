"""Small action likelihood correction. No project names or task labels in the forecast."""
from model import *
from scipy.optimize import minimize
from evaluation import grade,combined

def evidence(x,keys):
    c=lambda k:x[:,keys.index(k)].astype('d')
    base=np.clip(c('base_rate'),.0002,.65)
    weighted=(c('all_f')+4*base)/(c('all_n')+4.)
    recent=(c('decay120_f')+4*weighted)/(c('decay120_n')+4)
    local=(c('decay10_f')+4*recent)/(c('decay10_n')+4)
    status=np.clip(.5*local+.5*recent,1.e-6,1-1.e-6)
    def odds(p):return logit(np.clip(p,1.e-7,1-1.e-7))
    f={}
    f['bias']=np.ones(len(x))
    f['contrast']=np.clip(odds(weighted)-odds(base),-4.,4.)
    f['trend']=np.clip(odds(local)-odds(weighted),-4.,4.)
    f['last']=c('last_fail')
    f['solitary']=c('solo')/(c('all_f')+1.)
    f['rarely_run']=1.-c('history_prop')
    f['fresh']=1./np.sqrt(1+c('all_n'))
    f['intermittent']=c('all_f')/(1.+c('all_f'))-c('all_rate')
    f['shock']=np.minimum(1.,np.exp(-.05*c('since_bad')))*(c('all_f')>0)
    # No current roster size, timestamp, file or job id. Explicit interaction with prior support.
    mid=len(f)
    f['scope']=np.log1p(c('path_volume'))-np.log(3)
    f['fresh_paths']=c('path_unfamiliar')
    f['prior_builds']=np.log1p(c('path_mean_freq'))
    f['terms']=np.log1p(c('word_volume'))
    f['name']=c('core_hits')
    f['name_path']=c('stem_hits')
    f['word']=c('word_share')
    f['similar']=c('word_jac')
    f['path_text']=c('context_jac')
    f['context']=c('context_share')
    effect=f['name']+f['similar']
    f['overlap_known']=effect*(c('all_f')>0)
    f['overlap_ratio']=effect/np.sqrt(c('path_volume'))
    f['coverage']=np.log1p(c('context_rare'))
    for tag in ('path_raw','path_sim','core_sim','context_sim'):
        f[tag+'_peak']=c(tag+'_peak') if tag!='path_raw' else np.log1p(c(tag+'_peak'))
        f[tag+'_broken']=np.log1p(c(tag+'_broken')*10.)
        seen=c(tag+'_seen')
        bad=c(tag+'_count')
        # Posterior departure from local base rate, with smoothing to discourage single matches.
        for n in (1.,10.):
            posterior=(bad+n*status)/(seen+n)
            f[tag+'_'+str(n)]=np.clip(odds(posterior)-odds(status),-5.,5.)
        f[tag+'_extra']=np.log1p(bad)
        f[tag+'_witness']=np.log1p(seen)
    z=np.stack(list(f.values()),axis=1)
    assert np.isfinite(z).all()
    return odds(status),z,mid,list(f)

def sample_file():
    path=RAW/'fitting.npz'
    if not path.exists():
        a=sample()
        keys=a.pop('keys')
        # Recover which training job each unweighted row belongs to from its recorded position.
        job_ids=[]
        previous_pairs=[]
        for i,k in enumerate(load(D/'bundles.json')['fit']):
            jobs,o,r,y=practice(k)
            if not jobs:continue
            for j,(s,t) in enumerate(zip(o,o[1:])):
                b=int(y[s:t].sum())
                job_ids.extend([i*100000+j]*(b+min(32,int(t-s)-b)))
                if b and t-s>b:previous_pairs.extend([i*100000+j]*min(128,12*b))
        assert len(job_ids)==len(a['index']) and len(previous_pairs)==len(a['pairs'])
        np.savez(path,**a,keys=np.array(keys),jobs=job_ids,pair_jobs=previous_pairs)
    with np.load(path,allow_pickle=False) as f:
        data={k:f[k] for k in f.files}
        data['keys']=data['keys'].tolist()
    return data

def objective(b,x,prior,labels,weights,differential,contrast,importance,decay):
    logits=x@b+prior
    base=(np.logaddexp(0.,logits)-labels*logits)@weights
    grad=(expit(logits)-labels)*weights@x
    if importance:
        differ=differential@b+contrast
        pairwise=np.logaddexp(0.,-differ).mean()
        grad-=(expit(-differ)@differential)*(importance/len(differ))
    else:pairwise=0.
    return float(base+importance*pairwise+decay*.5*(b@b)),grad+decay*b

def solve(data,seed=151,mode='relative',fraction=1.,prepared=None):
    before,z,bound,fields=prepared if prepared is not None else evidence(data['x'],data['keys'])
    rng=np.random.default_rng(seed)
    job,inv=np.unique(data['jobs'],return_inverse=True)
    family=job//100000
    chosen=np.zeros(len(job),bool)
    # Nested sample per training project, plus a project-neutral resampling weight.
    for p in np.unique(family):
        ids=np.flatnonzero(family==p)
        chosen[rng.permutation(ids)[:max(1,int(len(ids)*fraction))]]=True
    multiplier=np.clip(rng.exponential(1.,len(job)),.25,3.)
    w=data['w']*multiplier[inv]
    k=chosen[inv]
    ix=data['index'][k]
    label=data['y'][ix].astype('d')
    pair=data['pairs']
    pair=pair[chosen[np.searchsorted(job,data['pair_jobs'])]]
    if mode=='history':z=z[:,:bound]
    if mode=='no_offset':before=np.full(len(z),-4.8)
    if mode=='shuffled':
        label=label[rng.permutation(len(label))]
        pair=pair.copy()
        segment=rng.random(len(pair))<.5
        pair[segment]=pair[segment,::-1]
    left,right=pair.T
    chosen_w=w[k].astype('d')
    chosen_w/=chosen_w.sum()
    args=(z[ix],before[ix],label,chosen_w,z[left]-z[right],before[left]-before[right],
          0. if mode=='likelihood' else .06,.001)
    result=minimize(objective,np.zeros(z.shape[1]),args=args,jac=True,method='L-BFGS-B',
        options=dict(maxiter=160,gtol=5.e-7,ftol=1.e-10))
    if not result.success:raise RuntimeError(result.message)
    return dict(mode=mode,seed=seed,fraction=fraction,parameters=result.x.tolist(),
                objective=float(result.fun),grad=float(abs(result.jac).max()),
                iterations=int(result.nit),fields=fields[:z.shape[1]],rows=len(ix),pairs=len(pair))

def predict_small(models,x,keys):
    offset,z,bound,fields=evidence(x,keys)
    outputs=controls(x,keys)
    outputs['prior']=expit(offset)
    for name,pool in models.items():
        b=np.array([v['parameters']for v in pool])
        assert all(v['fields']==fields[:b.shape[1]]for v in pool)
        prior=offset if pool[0]['mode']!='no_offset' else np.full(len(z),-4.8)
        # One mean parameter vector for production. Evaluate deterministically in a fixed feature order.
        outputs[name]=expit(prior+np.sum(z[:,:b.shape[1]]*b.mean(0),axis=1))
        if name=='relative':
            for j,v in enumerate(b):outputs['repeat'+str(j)]=expit(prior+np.sum(z*v,axis=1))
    return outputs

def apply_small(models,project):
    out=defaultdict(list)
    for keys,b,x in blocks(project):
        for start in range(0,len(x),8192):
            for name,value in predict_small(models,x[start:start+8192],keys).items():out[name].append(value)
    return {k:np.concatenate(seq)for k,seq in out.items()}

def train(mode):
    f=D/('candidate-'+mode+'.json')
    if f.exists():return load(f)
    data=sample_file()
    t=time.perf_counter()
    mat=evidence(data['x'],data['keys'])
    models={}
    settings=[(m,m,1.) for m in ['relative','likelihood','history','shuffled','no_offset']]
    if mode=='curves':settings=[('n'+str(n),'relative',n/8.)for n in (1,2,4,8)]
    for name,m,share in settings:
        models[name]=[solve(data,seed=s,mode=m,fraction=share,prepared=mat)for s in SEEDS]
        print(name,round(time.perf_counter()-t,1),flush=True)
    put(f,models)
    return models

def run(mode):
    assert __debug__
    small=train(mode)
    panel={}
    for project in load(D/'bundles.json')['dev']:
        arr=apply_small(small,project)
        panel[project]=grade(project,arr,set(small)|{'prior','smoothed'})
    summary=combined(panel)
    put(D/('transport-'+mode+'.json'),dict(summary=summary,table=panel))
    for k in summary:
        if k in small or k in ('prior','size','smoothed','spelling')or k.startswith('repeat'):
            print(k,*[round(summary[k].get(q,-1),4)for q in ('attention','hit','five','investigate','brier')])
if __name__=='__main__':run(sys.argv[1])
