"""Independent groups and learned mixtures. Never fit a critic on the held person's ratings."""
from repeated import *
from scipy.special import softmax
import code_people as code
from scipy.linalg import eigh
from time import perf_counter

def data(domain):
    if domain=='sites':
        x,y,parts,deep,thumb,side,group,info=setup()
        return x,y,parts,side,group,np.full(x.shape[1],'web'),(deep,thumb),info
    if domain=='code':
        r,parts,lang,stamps,measured,group,side,info=code.catalog()
        return r,r,parts,side,group,lang,(measured,stamps),info
    raise ValueError(domain)
def response(domain,trial,features,allowed):
    if domain=='sites':
        shared,_=base(trial,allowed,*features,False)
        kernel= basis(*features,allowed)[0]
    else:
        kernel,_=code.support_kernels(*features,allowed)
        shared=code.common(trial,allowed,kernel,False,features[0])
    p=shared['shared']
    train=kernel[np.ix_(allowed,allowed)]
    val,u=eigh(train)
    select=np.flatnonzero(val>1.e-6)[-32:]
    X=(kernel[:,allowed]@u[:,select])/np.sqrt(val[select])
    # Projection into a shared learned feature basis. Held items affect no eigenvector.
    return p,X

def fitting(m,y,x,p,reg):
    """Solve weighted least squares separately with a free intercept per rater."""
    count=m.sum(1).clip(min=1)
    mean=(m@x)/np.sqrt(count[:,None])
    occupancy=p.T@m
    rhs=p.T@(y@x)
    coeff=[]
    for j,w in enumerate(p.T):
        gram=x.T@(x*occupancy[j,:,None])-mean.T@(mean*w[:,None])
        coeff.append(solve(gram+reg*np.eye(len(gram)),rhs[j],assume_a='pos'))
    return np.array(coeff)
def loss(m,observed,predictions):
    """Only rating differences within one person matter. Missing entries have zero influence."""
    centered=center(observed,m)
    loc=m@predictions
    residual=m@(predictions**2)-2*centered@predictions-(loc**2)/m.sum(1,keepdims=True).clip(min=1)
    return residual
def regression_test():
    rng=np.random.default_rng(3498)
    x=rng.normal(size=(11,4))
    scores=rng.normal(size=(20,11))
    mask=(rng.random((20,11))>.6).astype('d')
    weights=softmax(rng.normal(size=(20,5)),axis=1)
    w=fitting(mask,center(scores,mask),x,weights,1.7)
    pred=x@w.T
    distances=loss(mask,scores,pred)
    largest=0.
    for j in range(5):
        h=1.7*np.eye(4);b=np.zeros(4)
        for i in range(len(scores)):
            use=mask[i].astype(bool)
            if not use.any():continue
            u=x[use]-x[use].mean(0)
            r=scores[i,use]-scores[i,use].mean()
            h+=weights[i,j]*(u.T@u)
            b+=weights[i,j]*(r@u)
            err=np.sum((u@w[j]-r)**2)-np.sum(r*r)
            largest=max(largest,abs(distances[i,j]-err))
        largest=max(largest,abs(np.linalg.solve(h,b)-w[j]).max())
    assert largest<1.e-9
    return float(largest)
def independent(s,y,x,seed):
    rng=np.random.default_rng(seed)
    n=len(y)
    # No shared supervision, only a common feature representation.
    members=rng.permutation(n)%50
    w=np.eye(50)[members]
    assert (w.sum(1)==1.).all()
    z=fitting(s,center(y,s),x,w,1.2)
    return z,np.full(50,.02)
def specialize(mask,y,x,starting,k,seed):
    rng=np.random.default_rng(seed)
    # Learn centroids on residuals from the shared estimate.
    value=center(y-starting[None],mask)
    count=mask.sum(1)
    variance=(value*value).sum()/max(1,(count-1).clip(min=0).sum())
    xseed=rng.normal(size=(k,x.shape[1]))
    proposal=x@xseed.T
    proposal*=np.sqrt(variance)*.55/proposal.std()
    pi=np.full(k,1/k)
    for i in range(12):
        # Anneal to reveal differences even when the average prior fits most people.
        noise=variance*(.70-.32*min(i,6)/6)
        weights=softmax(np.log(pi)[None,:]-loss(mask,value,proposal)/(2*noise),axis=1)
        safe=weights*(count>1)[:,None]
        pi=(safe.sum(0)+3)/(safe.sum()+3*k)
        estimates=fitting(mask,value,x,safe,1.4)
        estimates-=pi@estimates
        proposal=x@estimates.T
    return estimates,pi

def thermometer(values,train,panel,prior,groups):
    """Estimate observation noise and response scale on validation people, with training images only."""
    active=values[:,train]
    median=panel[train]
    centered=center(active-(median@prior)[None],active>0)
    v=(centered*centered).sum()/max(1,((active>0).sum(1)-1).clip(min=0).sum())
    choices=np.array([.15,.35,.7,1.2,2.4,6.,20.])*max(v,.001)
    radii=np.array([.25,.5,.75,1.,1.5])
    cost=np.zeros((len(choices),len(radii)))
    rng=np.random.default_rng(68869)
    for it in range(3):
        side=rng.permutation(int(groups.max())+1)[groups[train]]%2
        for i in [0,1]:
            known=active[:,side==i]
            other=active[:,side!=i]
            target=median[side!=i]
            shared=target@prior
            m=(known>0).astype('d')
            h=loss(m,known,median[side==i])
            y=other>0
            shared_res=center(other-shared[None],y)
            for k,t in enumerate(choices):
                w=softmax(np.log(prior)-h/(2*t),axis=1)
                r=center((w-prior)@target.T,y)
                cost[k]+=(r*r).sum()*radii**2-2*radii*(r*shared_res).sum()
    tau,alpha=np.unravel_index(cost.argmin(),cost.shape)
    return float(choices[tau]),float(radii[alpha]),float(v)

def diagnostics(w,interval):
    # Effective rank of the ensemble across held, unlabeled item scores.
    v=interval-interval.mean(0)
    corr=np.corrcoef(v.T)
    positive=np.linalg.eigvalsh(corr).clip(min=0)
    ranks=positive.sum()**2/np.sum(positive**2)
    deviations=interval-interval.mean(1,keepdims=True)
    s=np.linalg.svd(deviations,compute_uv=False)
    return dict(raw_dimension=float(ranks),contrast_dimension=float(np.sum(s*s)**2/np.sum(s**4)),
        mean_correlation=float(corr[np.triu_indices(len(corr),1)].mean()),effective_members=float((1/(w**2).sum(1)).mean()))
def controls(domain):
    archive=CACHE/('response-forecasts.npz' if domain=='sites'else 'code-predictions.npz')
    meta=load(ROOT/('response-forecasts.json' if domain=='sites' else 'code-predictions.json'))
    assert sha(archive)==meta['digest']
    with np.load(archive)as f:
        return {k:f['novel-'+k].copy()for k in ('personal','shared','convention')}
def method(domain):
    files=['perspectives.py','perspectives.md','view_score.py','code_people.py','repeated.py','../resampling.py',
           'response-forecasts.json','code-predictions.json','responses.json','visual-pages.json','../readability/corpus.py']
    return dict(method={f:sha(ROOT/f)for f in files},domain=domain)
def forecast(domain):
    check=regression_test()
    first=perf_counter()
    x,y,(a,b,c),side,group,lang,features,inputs=data(domain)
    out={}
    meta={}
    saved={}
    for i in range(2):
        train=np.flatnonzero(side!=i)
        test=np.flatnonzero(side==i)
        assert not set(group[train])&set(group[test])
        def available(part,single=False):
            full=np.zeros((len(part),len(side)))
            chosen=np.ix_(part,train)
            full[:,train]=x[chosen] if single else average(x[chosen],y[chosen])
            assert not full[:,test].any()
            return full
        learned=available(a)
        dev=available(b)
        hold=available(c)
        once=available(c,True)
        common,X=response(domain,learned,features,train)
        m=(learned[:,train]>0).astype('d')
        observed=learned[:,train]
        for k in (0,5,12,50):
            name='separate' if k==0 else 'views'+str(k)
            if k==0:
                coeff,prior=independent(m,observed,X[train],8678+i)
                profiles=X@coeff.T
            else:
                coeff,prior=specialize(m,observed,X[train],common[train],k,4391+i+k)
                profiles=X@coeff.T+common[:,None]
            tau,gain,variance=thermometer(dev,train,profiles,prior,group)
            def update(obs):
                active=obs[:,train]
                scores=loss((active>0).astype('d'),active,profiles[train])
                return softmax(np.log(prior)-scores/(2*tau),axis=1)
            w=update(hold)
            swapped=np.roll(w,1,axis=0)
            personal=update(once)
            target=profiles[test]
            avg=target@prior
            x0=w@target.T
            adjusted=lambda weights:avg[None]+gain*((weights-prior)@target.T)
            group_scores=dict(equal=target.mean(1),prior=avg,posterior=adjusted(w),uncalibrated=x0,exchanged=adjusted(swapped),single=adjusted(personal))
            for variant,vals in group_scores.items():
                key=name+'-'+variant
                out.setdefault(key,np.zeros_like(hold,dtype=np.float32))[:,test]=vals
            details=diagnostics(w,target)
            meta[name+'-'+str(i)]=dict(tau=tau,gain=gain,variance=variance,**details)
            prefix=f'{name}_{i}_'
            for tag,v in [('panel',profiles),('prior',prior),('temperature',np.array([tau,gain]))]:
                saved[prefix+tag]=v
            print(domain,name,i,'temp',round(tau,3),'gain',gain,'seconds',round(perf_counter()-first,2),flush=True)
    original=controls(domain)
    assert np.allclose(out['views50-prior'],original['shared'],atol=2.e-6)
    out.update(original)
    assert all(np.isfinite(v).all() for v in out.values())
    def record(path,table):
        if not path.exists():
            temp=path.with_suffix('.partial.npz')
            np.savez(temp,**table)
            temp.rename(path)
        else:
            with np.load(path)as prior:
                assert set(prior.files)==set(table)
                for k,v in table.items():assert np.allclose(prior[k],v,atol=.000001),k
        return sha(path)
    mark=record(CACHE/f'view-{domain}-answers.npz',out)
    subjects=record(CACHE/f'view-{domain}-prior.npz',saved)
    put(ROOT/f'panels-{domain}.json',dict(design=sha(ROOT/f'view-{domain}-lock.json'),forecast=mark,
            models=subjects,inputs=inputs,checks=check,diagnostics=meta))
if __name__=='__main__':
    assert __debug__
    for domain in sys.argv[1:]:
        assert domain in ('sites','code')
        put(ROOT/f'view-{domain}-lock.json',method(domain))
        forecast(domain)
