"""Compare one dynamic program to enumeration and actual neural derivatives."""
from geometry import *
from exact import options
from lesson import parent,key
from learn import C
def main():
    rng=np.random.default_rng(3116)
    torch.manual_seed(23478)
    worst=np.zeros(4)
    examples=0
    for i in range(64):
        n=int(rng.integers(1,6))
        v=int(rng.integers(1,7))
        real=rng.integers(0,2,size=n).astype(bool)
        ptr=rng.integers(0,n,(1,v,3))
        bank=[np.flatnonzero(ptr[0,:,0]==j)for j in range(n)]
        b=dict(c=torch.tensor(real)[None,:,None],ptr=torch.tensor(ptr),cmask=torch.ones((1,n),dtype=torch.bool),
               vmask=torch.ones((1,v),dtype=torch.bool))
        draw=lambda *x:torch.randn(*x,dtype=torch.double)
        scale=1 if i%5 else 50
        scores=legal(tuple(scale*draw(1,*s)for s in [(n,6),(v,3),(5,)]),b)
        d=WIDTH
        features=tuple(draw(*s.shape,d)for s in scores)
        z,u,c=coefficients(scores,features,b)
        y=torch.tensor(list(options(real,bank)))
        examples+=len(y)
        weights=observed(tuple(a.expand(len(y),*a.shape[1:]) for a in scores),y)
        params=[]
        for j in range(d):
            params.append(observed(tuple(x[...,j].expand(len(y),*x.shape[1:-1])for x in features),y))
        g=torch.stack(params,1)
        p=weights.softmax(0)
        ref=p@g
        cov=((g-ref).T*p)@(g-ref)
        worst[:3]=np.maximum(worst[:3],[abs(float(z-weights.logsumexp(0))),float((u-ref).abs().max()),float((c-cov).abs().max())])
    # Compute actual directional derivatives on complete neural observations, including padding.
    train=Data('train');net=parent(1127).double()
    design=directions()
    ix=np.array([0,5,11,45,1387,16014,39588,52762,56307])
    b=tensors(train.batch(ix))
    b={k:v.double()if v.dtype.is_floating_point else v for k,v in b.items()}
    with watch(net)as captured:s=net(b)
    params=embedding(captured,design)
    z,mean,cov=coefficients(s,params,b)
    zeros=torch.zeros(WIDTH,dtype=torch.double,requires_grad=True)
    for k in range(WIDTH):
        theta=.0003
        with torch.no_grad():
            for head,g in zip(heads(net),design):
                head.weight.add_(theta*g[:,:-1,k]);head.bias.add_(theta*g[:,-1,k])
            perturbed=net(b)
            for head,g in zip(heads(net),design):
                head.weight.sub_(theta*g[:,:-1,k]);head.bias.sub_(theta*g[:,-1,k])
            for m,base,p in zip(perturbed,s,params):
                valid=base>INF/2
                assert (m[~valid]==base[~valid]).all()
                worst[3]=max(worst[3],float(((m[valid]-base[valid])/theta-p[...,k][valid]).abs().max()))
    # Check the earlier first-derivative routine independently. A finite first
    # derivative can hide NaN second derivatives at the masked sentinel.
    hessian_faults=[]
    z1=torch.tensor(-1.e6,dtype=torch.double)
    probe=lambda a:torch.logaddexp(a,z1)
    zero=torch.tensor(0.,dtype=torch.double)
    invalid=int(not torch.isfinite(torch.autograd.functional.hessian(probe,zero)))
    additional=0
    for i in range(len(ix)):
        def logz(direction):
            ds=tuple(x+torch.matmul(p,direction)*(x>INF/2) for x,p in zip(s,params))
            return partition(ds,b)[i]
        q=logz(zeros)
        u,=torch.autograd.grad(q,zeros)
        old=torch.autograd.functional.hessian(logz,zeros)
        if not torch.isfinite(old).all():hessian_faults.append(int(i))
        else:assert (old-cov[i]).abs().max()<1.e-7
        cols=int(b['cmask'][i].sum())
        num=b['c'][i,:cols,0].numpy().astype(bool)
        locations=b['ptr'][i,b['vmask'][i],0].numpy()
        offered=[np.flatnonzero(locations==j) for j in range(cols)]
        labels=torch.tensor(list(options(num,offered)))
        additional+=len(labels)
        def all_scored(direction):
            ds=tuple((x[i]+torch.matmul(p[i],direction)).expand(len(labels),*x.shape[1:]) for x,p in zip(s,params))
            return observed(ds,labels).logsumexp(0)
        v=torch.autograd.functional.hessian(all_scored,zeros)
        assert torch.isfinite(v).all() and (all_scored(zeros)-q).abs()<1.e-9
        worst[:3]=np.maximum(worst[:3],[abs(float(q.detach()-z[i].detach())),float((u-mean[i].detach()).abs().max()),
                       float((v-cov[i].detach()).abs().max())])
    assert np.isfinite(worst).all()and worst.max()<1.e-7,worst
    trial=[np.einsum('...ik,...jk->...ij',g,g)for g in [rng.normal(size=shape)for shape in [(40,8,7),(30,10,8,6),(30,8,5)]]]
    choices,profile=choose(*trial,rng.permutation(30))
    assert len(choices)==30 and profile['total_reduction']>0.
    fixed=np.eye(2);test=np.array([np.diag([2.,0.]),np.diag([0.,7.])])
    idx,_,g=update(fixed,np.diag([80.,1.]),test,1.)
    assert idx==0 and np.allclose(g,[160/3,7/8])
    bad=0
    for f in [lambda:choose(*trial,[0]*30),lambda:choose(trial[0],np.zeros_like(trial[1]),trial[2],range(30)),
              lambda:update(fixed,fixed,test,-.1),
              lambda:coefficients(tuple(torch.full_like(x,float('nan'))for x in s),params,b),
              lambda:coefficients(tuple(torch.full_like(x,INF)for x in s),params,b)]:
        try:f()
        except ValueError:bad+=1
        else:raise AssertionError
    stats=dict(examples=examples,questions=len(ix),width=WIDTH,max_error=worst.tolist(),
        projected_parameters=sum(a.numel()//WIDTH for a in design),checked_directions=WIDTH,non_admissible=bad,
        independent=profile,source=sha(D/'geometry.py'),check=sha(D/'geometry_check.py'),proposal=sha(D/'practice-geometry.md'),
        old_logaddexp_nonfinite=invalid,old_hessian_faults=hessian_faults,training_alternatives=additional,
        weights=sha(C/key(1127)/'best.pt'))
    print(stats,flush=True)
    put(D/'geometry-check.json',stats)
if __name__=='__main__':
    assert __debug__
    main()
