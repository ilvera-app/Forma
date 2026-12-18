"""Independent finite enumeration of legal programs, gradients and multiple alternatives."""
from relation import *
import itertools,random

def combine(choices,op):
    return [int(i)*3+int(o) for i in choices for o in range(3 if op else 1)]
def options(numeric,bank):
    # Explicit reference enumeration. Used only on very small finite examples.
    for c,t in enumerate(numeric):
        for op in range(6) if t else (0,3):
            values=[[-1]+combine(g,int(numeric[j])) if c!=j else [-1] for j,g in enumerate(bank)]
            for group in itertools.product(*values):
                active=[k for k in group if k>=0]
                if len(active)<=K:
                    yield [c*6+op,len(active),*active,*([-1]*(K-len(active)))]

def top(scores,ptr,cols,count,idx,limit=8):
    # State = number of selected outputs (0 or 1) and number of predicates. A legal continuation
    # depends on this state alone. Keeping the top limit prefixes per state therefore suffices.
    s,v,n=scores
    x=s[idx,:cols].tolist()
    z=v[idx,:count].tolist()
    states={(0,0):[(0.,-1,())]}
    grouped=[[]for _ in range(cols)]
    for i,c in enumerate(ptr[idx,:count,0].tolist()):
        grouped[c].extend((value,i*3+j) for j,value in enumerate(z[i]) if value>INF/2)
    for c,values in enumerate(grouped):
        nxt={k:list(p) for k,p in states.items()}
        for (used,size),prefixes in states.items():
            if used==0:
                out=nxt.setdefault((1,size),[])
                out.extend((a+w,c*6+j,seq)for a,b,seq in prefixes for j,w in enumerate(x[c]) if w>INF/2)
            if size<K and values:
                out=nxt.setdefault((used,size+1),[])
                out.extend((a+w,b,seq+(i,))for a,b,seq in prefixes for w,i in values)
        states={k:sorted(v0,reverse=True)[:limit]for k,v0 in nxt.items()}
    co=n[idx].tolist()
    candidates=[(a+co[num],b,seq)for (used,num),p in states.items()if used for a,b,seq in p]
    return sorted(candidates,reverse=True)[:limit]

def check():
    assert __debug__
    gen=torch.Generator().manual_seed(751)
    rng=random.Random(582)
    trials=worlds=0
    worst=0.
    for nc in range(1,7):
        for _ in range(32):
            num=[rng.randrange(2) for _ in range(nc)]
            nvalues=rng.randrange(0,8)
            owners=[rng.randrange(nc) for j in range(nvalues)]
            slots=[[j for j,t in enumerate(owners)if t==c] for c in range(nc)]
            b=dict(c=torch.tensor(num).view(1,-1,1),ptr=torch.tensor(owners or [0]).view(1,-1,1),
                   cmask=torch.ones((1,nc),dtype=torch.bool),vmask=torch.arange(max(1,nvalues))[None]<nvalues)
            variables=tuple(torch.randn(*shape,dtype=torch.float64,requires_grad=True,generator=gen)
                            for shape in [(1,nc,6),(1,max(1,nvalues),3),(1,K+1)])
            scores=legal(variables,b)
            programs=list(options(num,slots))
            g=torch.tensor(programs)
            # Direct sum with one coordinate for each possible elementary choice.
            dim=nc*6+max(1,nvalues)*3+K+1
            X=torch.zeros((len(g),dim),dtype=torch.float64)
            ix=torch.arange(len(g))
            X[ix,g[:,0]]=1;X[ix,dim-(K+1)+g[:,1]]=1
            for col in g[:,2:].T:
                good=col>=0
                X[ix[good],nc*6+col[good]]=1
            weight=torch.cat([v.flatten() for v in variables])
            exact=X@weight
            expected=exact.logsumexp(0)
            computed=partition(scores,b)[0]
            grad=torch.autograd.grad(computed,variables)
            actual=torch.cat([z.flatten()for z in grad])
            truth=exact.softmax(0)@X
            error=max(float((computed-expected).abs().detach()),float(abs(truth-actual).max().detach()))
            assert error<1.e-10
            worst=max(worst,error)
            best,y=decode(scores,b)
            assert matches(best,g[exact.argmax()][None]).all()
            assert abs(float((y[0]-exact.max()).detach()))<1.e-10
            results=top(scores,b['ptr'],nc,nvalues,0)
            assert len(results)==min(len(g),8)
            for (value,t,c),j in zip(results,exact.argsort(descending=True)):
                assert t==g[j,0] and list(c)==[a for a in g[j,2:].tolist() if a>=0]
                assert abs(value-float(exact[j].detach()))<1.e-10
            worlds+=len(g);trials+=1
    print(trials,worlds,worst)
    put(D/'math-check.json',dict(worlds=trials,programs=worlds,worst=worst))
if __name__=='__main__':check()
