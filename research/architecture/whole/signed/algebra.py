"""Exact conditional distribution over a set of participants and a tree of operation bits."""
from sensing import *
import torch
from torch import nn
import torch.nn.functional as F
torch.set_num_threads(1)
torch.set_num_interop_threads(1)
torch.use_deterministic_algorithms(True)
NEG=-1.e6

def tree(labels):
    """Fit a dependence skeleton without using a reference during inference."""
    width=labels.shape[1]
    strength={}
    for i,j in itertools.combinations(range(width),2):
        table=np.full((2,2),.5)
        np.add.at(table,(labels[:,i],labels[:,j]),1.)
        p=table/table.sum()
        v=float(np.sum(p*np.log(p/(p.sum(1,keepdims=True)*p.sum(0,keepdims=True)))))
        strength[i,j]=strength[j,i]=v
    top=max(range(width),key=lambda j:sum(strength.get((j,i),0.)for i in range(width)))
    out=[(top,-1)]
    known={top}
    while len(out)<width:
        _,k,j=max((strength[i,j],-i,-j)for i in known for j in range(width)if j not in known)
        out.append((-j,-k))
        known.add(-j)
    return out

def counts(scores,counts):
    state=scores.new_zeros((len(scores),1))
    for j in range(scores.shape[1]):
        state=torch.logaddexp(F.pad(state,(0,1),value=NEG),F.pad(state+scores[:,j:j+1],(1,0),value=NEG))
    mass=state[:,1:]+counts
    total=mass.logsumexp(1)
    return mass,total
def logprob(outputs,tables,operations,order):
    scores,c,edges=outputs
    k=tables.long().sum(1)-1
    assert (k>=0).all()
    _,z=counts(scores,c)
    ix=torch.arange(len(k))
    p=(tables*scores).sum(1)+c[ix,k]-z
    parents=torch.full((operations.shape[1],),-1,dtype=torch.long)
    for child,parent in order:parents[child]=parent
    q=operations[:,parents.clamp(min=0)].long()*(parents>=0)
    logits=edges[ix,k].gather(2,q[:,:,None]).squeeze(2)
    terms=F.binary_cross_entropy_with_logits(logits,operations,reduction='none').sum(1)
    return p-terms
def best(outputs,order):
    s,c,a=outputs
    m,d=s.shape
    # axis 2 is the parent state; axis 3 is the operation's own state.
    logd=torch.stack([F.logsigmoid(-a),F.logsigmoid(a)],-1)
    descendants=[torch.zeros_like(c)[:,:,None].expand(-1,-1,2)for _ in order]
    optimum={}
    for j,parent in reversed(order):
        energy=logd[:,:,j]+descendants[j][:,:,None,:]
        message,decision=energy.max(3)
        optimum[j]=decision
        if parent>=0:descendants[parent]=descendants[parent]+message
        else:root=message[:,:,0]
    ranked=s.argsort(dim=1,descending=True,stable=True)
    accumulated=s.gather(1,ranked).cumsum(1)
    total=accumulated+c+root
    energy,k=total.max(1)
    sources=(ranked.argsort(1)<=k[:,None])
    result=torch.zeros((m,len(order)),dtype=torch.long)
    ix=torch.arange(m)
    for j,parent in order:
        column=0 if parent<0 else result[:,parent]
        result[:,j]=optimum[j][ix,k,column]
    return sources,result,energy

def marginals(outputs,order):
    s,c,a=outputs
    weights,z=counts(s,c)
    q=(weights-z[:,None]).exp()
    p=a.sigmoid()
    values=[None]*len(order)
    for j,parent in order:
        prob=p[:,:,j,0]
        if parent>=0:prob=prob+values[parent]*(p[:,:,j,1]-prob)
        values[j]=prob
    return q,torch.stack([(q*v).sum(1)for v in values],1)

def check():
    rng=np.random.default_rng(5993);torch.manual_seed(900)
    worst=grad=0.;n=0
    for i in range(120):
        size=int(rng.integers(1,6));h=int(rng.integers(2,7))
        path=tree(rng.integers(0,2,(38,h)))
        signals=tuple(torch.randn(shape,dtype=torch.double,requires_grad=True) for shape in [(1,size),(1,size),(1,size,h,2)])
        x=torch.tensor(list(itertools.product([0.,1.],repeat=size+h)),dtype=torch.double)
        x=x[x[:,:size].sum(1)>0]
        stubs,states=x[:,:size],x[:,size:]
        s,c,e=signals
        number=stubs.long().sum(1)-1
        ahead=(s*stubs).sum(1)+c[0,number]
        index=torch.arange(len(x))
        for child,parent in path:
            bits=states[:,parent].long() if parent>=0 else torch.zeros(len(x),dtype=torch.long)
            rate=e[0,number,child,bits]
            ahead=ahead+torch.where(states[:,child]>0,F.logsigmoid(rate),F.logsigmoid(-rate))
        p=ahead.softmax(0)
        first,second,raw=best(signals,path)
        assert torch.equal(torch.cat((first,second),1)[0].double(),x[ahead.argmax()])
        q,w=marginals(signals,path)
        density=logprob(signals,stubs[:1],states[:1],path)
        loss=ahead[0]-ahead.logsumexp(0)
        mismatch=torch.stack([(loss-density[0]).abs(),(w[0]-p@states).abs().max(),(raw[0]-ahead.max()).abs()])
        gradients=torch.autograd.grad(loss,signals)
        back=torch.autograd.grad(density.sum(),signals)
        worst=max(worst,float(mismatch.max().detach()))
        grad=max(grad,max(float((x-y).abs().max())for x,y in zip(gradients,back)))
        n+=len(x)
    print(n,worst,grad)
    assert worst<1.e-10 and grad<1.e-10
    put(D/'algebra-check.json',dict(cases=120,joint_states=n,worst=worst,gradient=grad,code=sha(D/'algebra.py')))
if __name__=='__main__':check()
