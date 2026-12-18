"""A differentiable alternative for future second-order training and independent checks.

Existing frozen fits rely on the first derivative only and remain unchanged.
"""
from geometry import *
from lesson import parent
from exact import options
from relation import reduce_choices
import platform

def plus(a,b):return torch.logsumexp(torch.stack((a,b),0),dim=0)

def normalize(scores,b):
    s,f,n=reduce_choices(scores,b)
    parts=torch.full_like(n,INF)
    parts[:,0]=0
    chosen=torch.full_like(parts,INF)
    impossible=torch.full_like(parts[:,:1],INF)
    for i in range(s.shape[1]):
        t=f[:,i:i+1]
        chosen=plus(plus(chosen,torch.cat([impossible,chosen[:,:-1]+t],1)),parts+s[:,i:i+1])
        parts=plus(parts,torch.cat([impossible,parts[:,:-1]+t],1))
    return (chosen+n).logsumexp(1)

def check():
    from torch.autograd.functional import hessian
    zero=torch.zeros((),dtype=torch.double)
    failures=[]
    for a,b in [(1.,0.),(0.,1.),(1.,1.)]:
        def minimal(z):return torch.logaddexp(a*z-1.e6,b*z)
        def alternative(z):return plus(a*z-1.e6,b*z)
        assert not torch.isfinite(hessian(minimal,zero))
        z=zero.clone().requires_grad_()
        assert torch.autograd.grad(minimal(z),z)[0]==b
        assert torch.autograd.grad(alternative(z),z)[0]==b
        assert hessian(alternative,zero)==0
        failures.append([a,b])
    rng=np.random.default_rng(2160)
    train=Data('train');net=parent(1127).double()
    design=directions()
    target=torch.zeros(WIDTH,dtype=torch.double)
    maxima=Counter()
    bad=0
    total=0
    for i in range(12):
        ids=rng.choice(train.n,17,replace=False)
        b=tensors(train.batch(ids))
        b={k:v.double()if v.dtype.is_floating_point else v for k,v in b.items()}
        with torch.no_grad(),watch(net)as captured:s=net(b)
        obs=embedding(captured,design)
        z,mean,cov=coefficients(s,obs,b)
        dense=lambda t:tuple(v+(q@t)*(v>INF/2) for v,q in zip(s,obs))
        weight=torch.from_numpy(rng.standard_normal(len(ids)))
        values=[]
        for name,f in [('first',partition),('second',normalize)]:
            obj=lambda t:f(dense(t),b)@weight
            q=target.clone().requires_grad_()
            y=obj(q)
            g,=torch.autograd.grad(y,q)
            maxima[name+'_value']=max(maxima[name+'_value'],float((y.detach()-z@weight).abs()))
            maxima[name+'_gradient']=max(maxima[name+'_gradient'],float((g-mean.T@weight).abs().max()))
            w=target.clone().requires_grad_()
            direction=torch.from_numpy(rng.normal(size=WIDTH)) if not values else values[0]
            values.append(direction)
            h=torch.autograd.functional.hvp(obj,w,direction)[1]
            if name=='first'and not torch.isfinite(h).all():bad+=1
            if name=='second':
                assert torch.isfinite(h).all()
                ref=torch.einsum('ijk,k,i->j',cov,direction,weight)
                maxima['alternative_hvp']=max(maxima['alternative_hvp'],float((ref-h).abs().max()))
        total+=len(ids)
        if i==0:
            alt=hessian(lambda t:normalize(dense(t),b)@weight,target)
            ref=torch.einsum('ijk,i->jk',cov,weight)
            assert torch.isfinite(alt).all()
            maxima['alternative_hessian']=float((alt-ref).abs().max())
    assert max(maxima.values())<1.e-7
    rec=dict(counts=dict(batches=i+1,cases=total,old_bad_hvp=bad),minimal=failures,differences=maxima,
          version=str(torch.__version__),source=sha(D/'differentiation.py'),old=sha(D/'relation.py'),
          active=sha(D/'geometry.py'),reference=sha(D/'geometry-check.json'))
    print(rec,flush=True)
    put(D/'differentiation.json',rec)
if __name__=='__main__':
    assert __debug__
    check()
