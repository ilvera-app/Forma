"""Budgeted inquiry. A clean explanation must survive further interventions before deployment."""
from .revision import *

def inspect(log,prior):
    lens,share=reconcile(log,prior)if prior else (None,True)
    if lens and not share:
        # Falsify the explanation that the role stayed the same but its law changed.
        local=fit(log,lens,False,False)[0]
        if any(np.any(local[a,x]!=y)for a,(x,y)in enumerate(log)):
            lens,share=None,True
    if not lens or len(lens)<N:
        fresh=discover(log)
        if fresh and len(fresh)>len(lens or {}):lens,share=fresh,True
    model,n=fit(log,lens,share,False)
    coherent=n==N and all(np.array_equal(model[a,x],y)for a,(x,y)in enumerate(log))
    if not coherent:return lens,share,model,False
    codes=np.stack([encode(lens[i])for i in range(N)],axis=1)
    for x,y in evidence(log):
        if share:
            if len(np.unique(codes[x]))<1<<len(lens[0]):return lens,share,model,False
        else:
            if any(len(np.unique(codes[x,j]))<1<<len(lens[j])for j in range(N)):return lens,share,model,False
    return lens,share,model,True

def cautious(prior,pool,ask,goals,seed):
    rng=np.random.default_rng(seed)
    order=rng.permutation(pool)
    log=[([],[])for _ in range(6)]
    lens=prior
    share=True
    paid=0
    history=[]
    def query(a,x):
        nonlocal paid
        while x in log[a][0]:x=int(rng.choice(pool))
        y=ask(a,x)
        log[a][0].append(x)
        log[a][1].append(y)
        paid+=1
        return x,y
    for target in [12,24,40,56,72,84]:
        basis=np.stack([encode(v)for _,v in sorted(lens.items())],axis=1)if lens else None
        while paid<target:
            a=paid%6
            x=int(order[paid])
            if paid>=6 and lens:
                a,x=local_choice(log,basis,order[paid:paid+96],share)
            elif paid>=12:
                active=[j for j,(u,v)in enumerate(log)if u!=v]
                if active:a=min(active,key=lambda j:len(log[j][0]))
            query(a,x)
        lens,share,model,ready=inspect(log,prior)
        trace=dict(cost=paid,roles=len(lens or {}),shared=share,covered=ready)
        history.append(trace)
        if ready and paid+12<=96:
            failures=0
            for a in list(range(6))*2:
                x,y=query(a,int(rng.choice(pool)))
                failures+=int(model[a,x]!=y)
            trace["failures"]=failures
            if not failures:return model,plans(model,goals),history
    return model,[()for g in goals],history
