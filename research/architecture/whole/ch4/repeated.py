"""Learn personal deviations across similar stimuli. No population response from held people."""
from supply import *
from collections import defaultdict
import numpy as np
from scipy.spatial.distance import cdist
from scipy.sparse.csgraph import connected_components
from sklearn.linear_model import Ridge
from scipy.special import expit
from scipy.linalg import solve
from resampling import comparisons

def setup():
    m=load(ROOT/'responses.json')
    assert m['hash']==sha(CACHE/'responses.npz') and sha(ROOT/'raters.py')==m['code']
    src=np.load(CACHE/'responses.npz')
    r=src['values'].astype(np.int64)
    web=src['web'].tolist()
    vis=CACHE/'visual-pages.npz'
    assert sha(vis)==load(ROOT/'visual-pages.json')['cache']
    img=np.load(vis)
    paths=img['ids'].tolist()
    ids=[k for k,name in enumerate(web)if name in paths]
    index=[paths.index(web[k]) for k in ids]
    assert len(set(index))==len(ids)==398
    ids0=np.full(len(web),-1)
    ids0[ids]=np.arange(len(ids))
    keep=np.bincount(r[:,0]*len(web)+r[:,1])[r[:,0]*len(web)+r[:,1]]==1
    allowed=(r[:,2:]>=1).all(1)&(ids0[r[:,1]]>=0)
    valid=allowed&keep
    a,b,u,v=r[valid].T
    b=ids0[b]
    x=np.zeros((m['raters'],len(index)),dtype=np.int8)
    y=x.copy()
    x[a,b]=u
    y[a,b]=v
    assert (x>0).sum()==(y>0).sum()==len(a)
    thumb=img['rgb'][index].reshape(len(index),-1).astype('d')/255.
    deep=img['signals'][index].astype('d')
    dist=cdist(thumb,thumb)/np.sqrt(thumb.shape[1])
    ids=deep[:,0]/np.linalg.norm(deep[:,0],axis=1,keepdims=True)
    total,group=connected_components((dist<.045)|(ids@ids.T>.985))
    rng=np.random.default_rng(774103)
    keys=rng.permutation(total)
    side=keys[group]%2
    n=len(x)
    order=rng.permutation(n)
    a,b,c=np.split(order,[int(n*.65),int(n*.8)])
    assert len(set(a)|set(b)|set(c))==n
    info=dict(permitted=int(valid.sum()),no_image=int((ids0[r[:,1]]<0).sum()),ambiguous=int((~keep&allowed).sum()),
              invalid=int((((r[:,2:]<1).any(1))&(ids0[r[:,1]]>=0)).sum()),
              sites=len(index),groups=int(total),panels=np.bincount(side).tolist(),people=[len(a),len(b),len(c)])
    return x,y,(a,b,c),deep,thumb,side,group,info
def scaled(k,train):
    avg=k[train].mean(axis=0)
    q=k-avg[None,:]-avg[:,None]+avg[train].mean()
    return q/np.diag(q)[train].mean()
def basis(deep,thumb,train):
    pieces=[scaled(a@a.T,train) for a in deep.transpose(1,0,2)]
    low=scaled(thumb@thumb.T,train)
    visual=sum(k*w for k,w in zip(pieces,(.30,.22,.20,.14,.14)))
    d=np.diag(visual)
    local=scaled(np.exp(-.6*(d[:,None]+d[None,:]-2*visual)),train)
    individual=np.stack(pieces+[low,local],0)
    return visual,individual
def center(rows,mask):
    return mask*(rows-(rows*mask).sum(1,keepdims=True)/mask.sum(1,keepdims=True).clip(min=1))
def average(x,y):return .5*(x.astype(float)+y)
def base(y,train,deep,thumb,known):
    look=np.arange(y.shape[1])if known else train
    q=y[:,look]
    membership=q>0
    assert membership.sum(0).min()>100
    raw=q.sum(0)/membership.sum(0)
    # Estimate relative scores after removing individual scale offsets.
    rel=center(q,membership).sum(0)/membership.sum(0)
    signal,kernels=basis(deep,thumb,train)
    def predict(k):
        a=k[np.ix_(look,look)]
        return k[:,look]@solve(a+.35*np.eye(len(look)),rel,assume_a='pos')
    if known:
        prior=rel
        pop=raw
    else:
        prior=predict(signal)
        pop=np.zeros(len(prior))
    crude=predict(kernels[5])
    prior=prior-prior[train].mean()
    convention=-np.diag(signal)
    return dict(shared=prior,popularity=pop,convention=convention,pixels=crude),kernels

def modifiers(support,m,prior,kernels):
    # support contains no responses to target pages and no Y or X target values
    ox=m.astype(float)
    obs=center(support,ox)
    spread=(np.square(obs).sum(1,keepdims=True)/ox.sum(1,keepdims=True).clip(min=1))**.5
    strength=1/(ox.sum(1,keepdims=True)+2)**.5
    p=center(np.broadcast_to(prior,m.shape),ox)
    # Shrink sensitivity to the majority direction before estimating residual taste.
    slope=((obs*p).sum(1,keepdims=True)+3)/((p*p).sum(1,keepdims=True)+3)
    correction=(obs-p*slope)/(spread+.5)
    vals=[np.broadcast_to(prior,m.shape),(slope-1)*prior,prior*(spread-1.6)]
    for k in kernels:
        vals.append((correction*strength)@k)
    return np.stack(vals,-1)

def contrast(x,m):
    mu=(x*m[:,:,None]).sum(1,keepdims=True)/m.sum(1,keepdims=True).clip(min=1)[:,:,None]
    return (x-mu)*m[:,:,None]
def fit(personal,prior,km,train,group):
    xx=[];yy=[]
    rng=np.random.default_rng(55315)
    for _ in range(3):
        assigned=rng.permutation(int(group.max())+1)[group]%2
        for i in [0,1]:
            support=train[assigned[train]==i]
            query=train[assigned[train]!=i]
            observed=np.zeros_like(personal)
            observed[:,support]=personal[:,support]
            # Each training row has a fresh support set limited to a subset of training images.
            v=modifiers(observed,observed>0,prior,km)[:,query,:]
            values=personal[:,query]
            labels=values>0
            keep=labels&(labels.sum(1,keepdims=True)>1)&((observed>0).sum(1,keepdims=True)>0)
            target=center(values,keep)
            xx.append(contrast(v,keep)[keep])
            yy.append(target[keep])
    x=np.concatenate(xx)
    y=np.concatenate(yy)
    model=Ridge(25.,fit_intercept=False).fit(x,y)
    assert model.coef_[0]>0
    return model.coef_

def pin():
    return {f:sha(ROOT/f)for f in ['repeated.py','repeated.md','response_score.py','raters.py','responses.json','visual-pages.json','../resampling.py']}
def infer():
    x,y,(a,b,c),deep,thumb,side,groups,info=setup()
    d={}
    details={}
    for i in [0,1]:
        train=np.flatnonzero(side!=i)
        test=np.flatnonzero(side==i)
        support=np.zeros((len(c),x.shape[1]))
        support[:,train]=average(x[np.ix_(c,train)],y[np.ix_(c,train)])
        # Exclude every evaluation participant from fitting, and the query sites for the transfer test.
        dev=np.zeros((len(b),x.shape[1]))
        dev[:,train]=average(x[np.ix_(b,train)],y[np.ix_(b,train)])
        assert np.all(support[:,test]==0) and np.all(dev[:,test]==0)
        for tag in ('novel','known'):
            seen=train if tag=='novel' else np.arange(len(thumb))
            common=np.zeros((len(a),x.shape[1]))
            common[:,seen]=average(x[np.ix_(a,seen)],y[np.ix_(a,seen)])
            shared,K=base(common,train,deep,thumb,tag=='known')
            prior=shared['shared']
            weights=fit(dev,prior,K,train,groups)
            details[tag+str(i)]=weights.tolist()
            for start in range(0,len(c),128):
                sl=slice(start,min(start+128,len(c)))
                obs=support[sl]
                person=modifiers(obs,obs>0,prior,K)@weights
                for name,all_scores in {**shared,'personal':person}.items():
                    key=tag+'-'+name
                    if key not in d:d[key]=np.zeros(support.shape,dtype=np.float32)
                    d[key][sl,test]=np.broadcast_to(all_scores,obs.shape)[:,test]
            d[tag+'-exchanged']=np.roll(d[tag+'-personal'],1,0)
    assert all(np.isfinite(s).all() for s in d.values())
    dest=CACHE/'response-forecasts.npz'
    if dest.exists():
        prev=np.load(dest)
        for k,r in d.items():assert np.array_equal(prev[k],r),k
    else:np.savez(dest,**d)
    put(ROOT/'response-forecasts.json',dict(coverage=info,weights=details,digest=sha(dest),lock=sha(ROOT/'response-lock.json')))
    print(info,details,flush=True)
if __name__=='__main__':
    assert __debug__
    if sys.argv[1]=='freeze':put(ROOT/'response-lock.json',pin())
    elif sys.argv[1]=='forecast':
        assert load(ROOT/'response-lock.json')==pin()
        infer()
    else:raise ValueError(sys.argv[1])
