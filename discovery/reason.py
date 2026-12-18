"""Learn a reusable coordinate system from unrelated transition logs. No environment imports."""
import itertools
from collections import defaultdict, Counter
import numpy as np

N=12
SIZE=1<<N
BITS=1<<np.arange(N)
STATES=np.arange(SIZE)
X=((STATES[:,None]&BITS)!=0).astype(np.int8)
SUP=[s for k in range(1,5)for s in itertools.combinations(range(N),k)]
WIDTH=np.array(list(map(len,SUP)))
def encode(s):
    return sum(X[:,j]<<k for k,j in enumerate(s))
CODES=np.stack([encode(s) for s in SUP],axis=1)
PERMS={k:list(itertools.permutations(range(k)))for k in range(1,5)}
PERMCODE={k:np.stack([encode(p)[:1<<k]for p in v])for k,v in PERMS.items()}

def evidence(log):
    return [(x,y)for x,y in log if len(x) and any(a!=b for a,b in zip(x,y))]

def identify(log):
    # A support is impossible if two observations agree there but disagree on output.
    valid=np.ones((N,len(SUP)),bool)
    for x,y in evidence(log):
        for i in range(len(x)):
            dif=X[y[i]]!=X[y[:i]]
            if not dif.any():continue
            bad=(CODES[x[i]]==CODES[x[:i]])
            valid&=~(dif.T.astype(np.uint8)@bad.astype(np.uint8)).astype(bool)
    choices=[]
    for row in valid:
        ids=np.flatnonzero(row)
        choices.append([SUP[i]for i in ids[WIDTH[ids]==WIDTH[ids[0]]]]if len(ids)else [])
    return choices

def table(code,i,log,k):
    t=np.full((len(log),1<<k),-1,dtype=np.int8)
    for a,(x,y)in enumerate(log):
        t[a,code[x]]=X[y,i]
    return t

def discover(log):
    # Individual roles become interchangeable if their entire observed truth
    # profiles coincide after a permutation, across unrelated actions.
    obs=evidence(log)
    options=identify(obs)
    singles=[i for i,v in enumerate(options)if len(v)==1]
    if not singles:return None
    k=Counter(len(options[i][0])for i in singles).most_common(1)[0][0]
    stable=[i for i in singles if len(options[i][0])==k]
    if len(stable)<2:return None
    bank={i:table(encode(options[i][0]),i,obs,k)for i in stable}
    ref=max(stable,key=lambda i:(bank[i]>=0).sum())
    master=bank[ref].copy()
    axes={ref:options[ref][0]}
    for _ in range(N):
        old=len(axes)
        for i in stable:
            if i in axes:continue
            candidates=bank[i][:,PERMCODE[k]].transpose(1,0,2)
            mask=(candidates>=0)&(master>=0)
            valid=np.flatnonzero(~((candidates!=master)&mask).any(axis=(1,2)))
            if len(valid)!=1:continue
            p=int(valid[0])
            axes[i]=tuple(options[i][0][j]for j in np.argsort(PERMS[k][p]))
            master=np.maximum(master,candidates[p])
        if len(axes)==old:break
    return axes if len(axes)>=2 else None

def sparse(log,prior=None):
    opts=identify(log)
    bundle=[]
    for i,c in enumerate(opts):
        if prior and i in prior:c=[prior[i]]
        if not c:c=[(i,)]
        bundle.append(c[0])
    return np.stack([encode(s)for s in bundle],axis=1)

def choose(log,axes,pool,step):
    codes=axes[pool]
    best=None
    for a,(x,y)in enumerate(log):
        if len(x)>=2 and x==y:continue
        support=np.bincount(axes[x].ravel(),minlength=16)
        # Prefer actions where an input simultaneously resolves many missing cells.
        fresh=support[codes]==0
        score=np.zeros(len(pool))
        for j in range(axes.shape[1]):
            different=(codes[:,:j]!=codes[:,j,None]).all(axis=1)
            score+=different&fresh[:,j]
        score+=.05*(1/(1+support[codes])).sum(axis=1)+.3/(1+len(x))
        score[np.isin(pool,x)]=-1
        j=int(np.argmax(score))
        option=(score[j],-len(x),a,int(pool[j]))
        if best is None or option>best:best=option
    if best is None:return step%len(log),int(pool[0])
    return best[2:]

def consistency(log,axes,ids):
    # Robust consensus across output locations. Revoke a role only when
    # independently supported observations contradict it.
    strikes=Counter()
    for x,y in evidence(log):
        vals=axes[x].ravel()
        bits=X[y][:,ids].ravel()
        z=np.bincount(vals*2+bits,minlength=32).reshape(-1,2)
        major=z.argmax(1)
        bad=(major[vals]!=bits)&(z.max(1)[vals]>=2)
        strikes.update((np.flatnonzero(bad)%axes.shape[1]).tolist())
    return strikes


def remap(log,lens):
    """Infer a replacement role by turning the shared law around. A conflicting
    output tells us which wiring could have produced that observation."""
    if not lens:return lens
    ids=sorted(lens)
    k=len(lens[ids[0]])
    cols=np.stack([encode(lens[i])for i in ids],axis=1)
    votes=consistency(log,cols,ids)
    stable=[j for j in range(len(ids))if votes[j]<2]
    obs=evidence(log)
    if len(stable)<len(ids)*.55:
        # A recurrent input tuple with different outcomes rejects a local law.
        # If local laws survive but pooling failed, separate the roles instead.
        credible=0
        for j,i in enumerate(ids):
            if all(len(set(zip(cols[x,j],X[y,i])))==len(set(cols[x,j]))for x,y in obs):
                credible+=1
        if credible>=.8*len(ids):return {}
        return None
    good={ids[j]:lens[ids[j]]for j in stable}
    if len(good)==N:return good
    xs=[u for x,y in obs for u in x]
    if len(xs)<10:return good
    laws=[]
    for x,y in obs:
        v=cols[x][:,stable].ravel()
        b=X[y][:,[ids[j]for j in stable]].ravel()
        ct=np.bincount(v*2+b,minlength=2<<k).reshape(-1,2)
        laws.extend([np.where(ct[:,0]==ct[:,1],-1,ct.argmax(1))]*len(x))
    indices=np.flatnonzero(WIDTH==k)
    base=CODES[np.ix_(xs,indices)]
    pred=np.take_along_axis(np.asarray(laws,dtype=np.int8)[:,None,:],
                            PERMCODE[k][:,base].transpose(1,0,2),axis=2)
    ys=[u for x,y in obs for u in y]
    for i in range(N):
        if i in good:continue
        loss=((pred>=0)&(pred!=X[ys,i,None,None])).sum(0)
        winners=np.argwhere(loss==0)
        if len(winners)==1:
            p,m=winners[0]
            good[i]=tuple(SUP[indices[m]][j]for j in PERMS[k][p])
    return good

def fit(log,lens,share=True,revise=True):
    ids=sorted(lens or {})
    coords=np.stack([encode(lens[i])for i in ids],axis=1)if ids else None
    if ids and share and revise:
        strikes=consistency(log,coords,ids)
        keep=[i for j,i in enumerate(ids)if strikes[j]<2]
        if len(keep)<len(ids)*.6:keep=[]
        ids=keep
    prior={i:lens[i]for i in ids}
    local=sparse(log,prior)if len(ids)<N or not share else None
    grid=np.stack([encode(prior[i])for i in ids],axis=1)if ids and share else None
    predictions=[]
    for x,y in log:
        v=X.copy()
        if x!=y:
            if local is not None:
                for i in range(N):
                    c=local[:,i]
                    t=np.full(16,-1,dtype=np.int8)
                    t[c[x]]=X[y,i]
                    v[:,i]=np.where(t[c]<0,v[:,i],t[c])
            if grid is not None:
                idx=grid[x].ravel()
                bit=X[y][:,ids].ravel()
                z=np.bincount(idx*2+bit,minlength=32).reshape(-1,2)
                v[:,ids]=np.where(z[grid,0]==z[grid,1],X[:,ids],z.argmax(1)[grid])
            # Do not overwrite training errors, they are evidence against the law.
        predictions.append(v@BITS)
    return np.stack(predictions),len(ids)

def plans(model,goals):
    # Search all short paths in the inferred world, enforcing path invariants.
    m=len(model)
    paths=[s for d in range(1,5)for s in itertools.product(range(m),repeat=d)]
    actions=np.array([list(s)+[m]*(4-len(s))for s in paths])
    result=[]
    transitions=np.vstack([model,STATES])
    for start,mask,want,guard,preference,preferred,cost in goals:
        state=np.full(len(paths),start)
        valid=np.ones(len(paths),bool)
        for a in actions.T:
            state=transitions[a,state]
            valid&=((state^start)&guard)==0
        valid&=((state^want)&mask)==0
        penalty=np.array(cost+[0])[actions].sum(1)+2*X[(state^preferred)&preference].sum(1)
        j=int(np.argmin(np.where(valid,penalty,100000)))
        result.append(paths[j]if valid[j]else ())
    return result

def reason(prior,pool,ask,goals,mode,budgets,seed):
    rng=np.random.default_rng(seed)
    log=[([],[])for _ in range(6)]
    pool=np.array(pool)
    order=rng.permutation(pool)
    lens=prior if mode not in ("scratch","sparse") else None
    basis=np.stack([encode(v)for _,v in sorted(lens.items())],axis=1)if lens else None
    snapshots={}
    for step in range(max(budgets)):
        a=step%6
        if basis is not None and mode not in ('random','balanced') and step>=6:
            a,x=choose(log,basis,order[step:step+96],step)
        else:x=int(order[step])
        if step>=12 and mode!="random" and (basis is None or mode=='balanced'):
            active=[j for j,(u,v)in enumerate(log)if u!=v]
            if active:a=min(active,key=lambda j:len(log[j][0]))
        while x in log[a][0]:x=int(rng.choice(pool))
        y=ask(a,x)
        log[a][0].append(x)
        log[a][1].append(y)
        if step+1 in budgets:
            candidate=lens
            if mode not in ("frozen","local","sparse")and (not candidate or len(candidate)<N or
                (basis is not None and max(consistency(log,basis,sorted(lens)).values(),default=0)>=2)):
                found=discover(log)
                if found and (not candidate or len(found)>=len(candidate)or len(found)>=N-1):
                    candidate=found
            share=mode not in ("local","sparse")
            if share and mode!="frozen" and candidate:
                update=remap(log,candidate)
                if update=={}:share=False
                elif update is None:candidate=discover(log)
                else:candidate=update
            model,used=fit(log,candidate,share,False)
            mismatch=sum(int(np.count_nonzero(model[j,x]!=y))for j,(x,y)in enumerate(log))
            if mismatch and share and mode not in ("frozen","sparse","local"):
                # Give the independent cold explanation a chance to disprove memory.
                alt=discover(log)
                test,span=fit(log,alt,True,False)
                residual=sum(int(np.count_nonzero(test[j,x]!=y))for j,(x,y)in enumerate(log))
                if residual<mismatch:
                    model,used,candidate=test,span,alt
                    mismatch=residual
            snapshots[str(step+1)]=(model,plans(model,goals),used,mismatch)
            if mode in ("full","scratch","short")and share:
                lens=candidate
                basis=np.stack([encode(v)for _,v in sorted(candidate.items())],axis=1)if candidate else None
    return snapshots
