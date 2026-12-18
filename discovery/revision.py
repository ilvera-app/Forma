"""Find a jointly consistent subset of remembered roles before using it."""
from .reason import *

def reconcile(log,lens):
    ids=sorted(lens)
    planes=np.stack([encode(lens[i])for i in ids],axis=1)
    constraints=set()
    for x,y in evidence(log):
        codes=planes[x]
        targets=X[y][:,ids]
        for c in np.unique(codes):
            zero=np.nonzero((codes==c)&(targets==0))[1]
            one=np.nonzero((codes==c)&(targets==1))[1]
            for i in zero:
                for j in one:constraints.add((1<<ids[i])|(1<<ids[j]))
    if not constraints:return lens,True
    # In every conflict at least one endpoint must change. Enumerate consistent
    # repairs, preferring the ones that revoke the fewest assumptions.
    valid=STATES
    for m in sorted(constraints):
        valid=valid[(valid&m)!=0]
    weight=X[valid].sum(1)
    best=valid[weight==weight.min()]
    drop=int(np.bitwise_or.reduce(best))
    stable={i:lens[i]for i in ids if not (1<<i)&drop}
    if len(stable)<len(ids)*.5:
        if sum((1<<i)in constraints for i in ids)<=1:return lens,False
        return None,True
    return remap(log,stable),True

def local_choice(log,basis,pool,shared):
    score=[]
    for a,(x,y)in enumerate(log):
        if len(x)>=2 and x==y:continue
        obs=basis[x]
        future=basis[pool]
        if shared:
            count=np.bincount(obs.ravel(),minlength=16)
            fresh=np.zeros(len(pool))
            for j in range(basis.shape[1]):
                fresh+=((count[future[:,j]]==0)&(future[:,:j]!=future[:,j,None]).all(1))
        else:fresh=np.zeros(len(pool))
        # Also challenge whether seemingly identical roles really share a law.
        individual=(future[:,None,:]==obs[None,:,:]).sum(axis=1)
        gain=(individual==0).sum(axis=1)+.2*(1/(1+individual)).sum(axis=1)
        utility=3*fresh+gain+.5/(1+len(x))
        utility[np.isin(pool,x)]=-1
        j=int(np.argmax(utility))
        score.append((utility[j],-len(x),a,int(pool[j])))
    return max(score)[2:]if score else (0,int(pool[0]))

def revised(prior,pool,ask,goals,budgets,seed):
    rng=np.random.default_rng(seed)
    order=rng.permutation(pool)
    log=[([],[])for _ in range(6)]
    out={}
    lens=prior
    share=True
    for step in range(max(budgets)):
        a=step%6
        x=int(order[step])
        if step>=6 and lens:
            basis=np.stack([encode(v)for _,v in sorted(lens.items())],axis=1)
            a,x=local_choice(log,basis,order[step:step+96],share)
        elif step>=12:
            active=[j for j,(u,v)in enumerate(log)if u!=v]
            if active:a=min(active,key=lambda j:len(log[j][0]))
        while x in log[a][0]:x=int(rng.choice(pool))
        y=ask(a,x)
        log[a][0].append(x)
        log[a][1].append(y)
        if step+1 in budgets:
            lens,share=reconcile(log,prior)if prior else (None,True)
            if not lens or (len(lens)<N and step+1>=48):
                alt=discover(log)
                if alt and len(alt)>len(lens or {}):lens,share=alt,True
            model,n=fit(log,lens,share,False)
            faults=sum(int(np.count_nonzero(model[j,x]!=y))for j,(x,y)in enumerate(log))
            if faults:
                alt=discover(log)
                test,span=fit(log,alt,True,False)
                residual=sum(int(np.count_nonzero(test[j,x]!=y))for j,(x,y)in enumerate(log))
                if residual<faults:
                    lens,share,model,n,faults=alt,True,test,span,residual
            out[str(step+1)]=(model,plans(model,goals),n,faults)
    return out
