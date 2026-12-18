"""Compare against all complete binary worlds and exhaustive subsets on small arbitrary matrices."""
from basis import *
from catalog import HERE,sha,put
import itertools,time

def dense(model):
    a=model.space
    weights=np.r_[np.exp(model.loutside),np.exp(model.prior).ravel()]
    active=[model.bg]
    if model.group:
        for j,t in itertools.product(range(a.m),range(T)):
            active.append(np.where(a.dense[:,j],model.success[:,t],model.bg))
    assert np.isclose(weights.sum(),1.,rtol=0.,atol=1.e-13)
    return weights,np.vstack(active)
def bins(n):return np.array(list(itertools.product((0,1),repeat=n)),dtype='i')
def main():
    rng=np.random.default_rng(349550)
    start=time.perf_counter()
    worst=dg=dm=dll=dlower=0.;closest=1.;enumerated=conditional=probes=gradients=trials=0
    for i in range(120):
        n=int(rng.integers(2,9));d=int(rng.integers(1,10))
        x=rng.integers(0,2,(n,d),dtype='B')
        if i%7==0:x[:,0]=0
        if i%8==0:x[:]=0
        if i%6==0:x[-1]=x[0]
        if i%5==0:x[:,-1]=x[:,0]
        b=Basis(x)
        assert np.array_equal(b.weight,x.sum(1))
        w=rng.normal(size=P)
        mode=['full','row','fixed','prior','fidelity','full'][i%6]
        model=Law(b,w,mode)
        prior,p=dense(model)
        states=bins(n)
        enumerated+=len(states)
        cond=np.where(states[:,None,:],p[None],1.-p[None]).prod(2)
        masses=cond@prior
        worst=max(worst,abs(masses.sum()-1))
        observed=states[rng.integers(len(states))]
        ll,deriv=model.likelihood(observed)
        ref=float(masses[np.all(states==observed,axis=1)][0])
        dll=max(dll,abs(ll-math.log(ref)))
        for k in range(P):
            step=np.eye(P)[k]*1.e-5
            top=Law(b,w+step,mode).likelihood(observed)[0]
            prev=Law(b,w-step,mode).likelihood(observed)[0]
            dg=max(dg,abs((top-prev)/2.e-5-deriv[k]))
            gradients+=1
        for trace in [[],[(a,observed[a])for a in rng.permutation(n)[:rng.integers(1,n)]]]:
            ww,unknown=model.posterior(trace)
            worst=max(worst,abs(ww.sum()+unknown-1))
            pred=model.predict(ww)
            eligible=np.ones(len(states),bool)
            for a,k in trace:eligible&=states[:,a]==k
            choices=sorted(set(range(n))-{u for u,k in trace})
            conditional+=len(choices)
            actual=masses[eligible]@states[eligible]/masses[eligible].sum()
            dm=max(dm,float(np.abs(actual[choices]-pred[choices]).max()))
            k=min(3,len(choices))
            route=model.select(k,trace)
            history=[]
            for loc in route:
                sel=[v for v in choices if v not in history]
                outcomes=eligible&~states[:,history].any(1)
                marginal=(masses[outcomes]@states[outcomes])/masses[outcomes].sum()
                assert np.isclose(marginal[loc],max(marginal[sel]),atol=1.e-9)
                history.append(loc)
            def value(t):
                return masses[eligible&states[:,t].any(1)].sum()/masses[eligible].sum()
            got=value(route)
            best=max(value(a)for a in itertools.combinations(choices,k))
            probes+=math.comb(len(choices),k)
            lower=1.-(1.-1./k)**k
            dlower=max(dlower,lower*best-got)
            closest=min(closest,got/best)
            trials+=1
            if trace:
                try:model.posterior([*trace,trace[0]])
                except ValueError:pass
                else:raise AssertionError('duplicate evidence')
        row=rng.permutation(n)
        columns=rng.permutation(d)
        other=Law(Basis(x[row][:,columns]),w,mode)
        assert np.allclose(other.predict(other.normalize(other.prior)[0]),model.predict(model.normalize(model.prior)[0])[row],atol=1.e-12)
        alternate,gs=other.likelihood(observed[row])
        assert abs(alternate-ll)<1.e-9 and np.abs(gs-deriv).max()<1.e-8
    print('max errors',worst,dm,dll,dg,dlower,'minimum fraction',closest,flush=True)
    assert max(worst,dm,dll,dlower)<1.e-9 and dg<1.e-7
    rec=dict(trials=i+1,complete=enumerated,predictions=conditional,parameters=gradients,policies=trials,
             subsets=probes,normalization=worst,prediction=dm,loglike=dll,grad=dg,lower_violation=dlower,
             lowest_greedy_ratio=closest,source=sha(HERE/'basis.py'),audit=sha(HERE/'checks.py'),theory=sha(HERE/'algebra.md'))
    put(HERE/'checks.json',rec)
    print(rec,'s',round(time.perf_counter()-start,2),flush=True)
if __name__=='__main__':
    assert __debug__
    main()
