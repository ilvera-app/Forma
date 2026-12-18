"""Infer a context-specific linear code for output features. No task labels or rule library."""
from dataclasses import dataclass
import torch

@dataclass
class Code:
    project: torch.Tensor
    values: torch.Tensor
    rank: torch.Tensor
    initial: torch.Tensor
    stage1: torch.Tensor
    used: torch.Tensor
    def select(self,index):
        return Code(*(v[index] for v in vars(self).values()))

def inverse(x):
    return torch.linalg.pinv(x,atol=1.e-7,rtol=1.e-7)

def agreement(x,y):
    # All common output coordinates at once. The projector is basis independent.
    w=inverse(x)@y
    delta=y-x@w
    vals,axes=torch.linalg.eigh(delta.mT@delta)
    p=(axes*(vals<1e-10).unsqueeze(-2))@axes.mT
    return p,w@p

def spectrum(x):
    # Tensor product activations of the unallocated channels. Each channel
    # modulates an entire feature map. No discrete program, permutation or label.
    f=torch.ones_like(x[:,:,:1])
    for gate in x.split(1,2):
        f=torch.cat([f,gate*f],2)
    return f.mT.unsqueeze(-1)

def layer(x,y,q,a,b):
    # x, q are residual features. The two sets of modulations share weights.
    t=a*x[:,None]
    p,w=agreement(t,y[:,None])
    v=(b*q[:,None])@w
    return p.sum(1),v.sum(1),w

def merge(p,v):
    inv=inverse(p)
    return p@inv,v@inv

def stages(x,y,q,c,t,depth):
    a,b=spectrum(c),spectrum(t)
    p,v,w=layer(x,y,q,a,b)
    proj,output=merge(p,v)
    first=proj.diagonal(dim1=-1,dim2=-2).sum(-1).round()
    if depth<2:return proj,output,first
    links=w.transpose(1,2).flatten(2)
    # Strip the already explained input and output subspaces. This reduces
    # the number of free parameters for the next order of interaction.
    out=y-y@proj
    remove=links@inverse(links)
    u=x-x@remove
    h=q-q@remove
    def expand(r,s):
        return torch.cat([r,(r[:,:,None]*s[:,:,:,None]).flatten(2)],2)
    z=expand(u,c)
    test=expand(h,t)
    count=torch.linalg.matrix_rank(z,atol=1e-6,rtol=1e-6)
    rest=torch.linalg.matrix_rank(out,atol=1e-6,rtol=1e-6)
    allow=(count+rest+4<=len(y[0]))&(rest>0)&(count>0)&(first>0)
    if allow.any():
        ids=allow.nonzero().flatten()
        extra,val,_=layer(z[ids],out[ids],test[ids],a[ids],b[ids])
        # Include only information orthogonal to the assigned code.
        rem=torch.eye(y.size(-1),dtype=y.dtype)-proj[ids]
        pp,vv=merge(rem@extra@rem,val@rem)
        proj[ids]+=pp
        output[ids]+=vv
    return proj,output,first

@torch.no_grad()
def discover(x,y,q,depth=2):
    x,y,q=x.double(),y.double(),q.double()
    n=x.size(1)
    append=lambda u:torch.cat([u,torch.ones_like(u[:,:,:1])],2)
    p,w=agreement(append(x),y)
    v=append(q)@w
    active=w[:,:-1].norm(dim=2)>1e-6
    k=(~active).sum(1)
    rank=lambda u:u.diagonal(dim1=1,dim2=2).sum(1).round().long()
    initial=rank(p)
    stage1=initial.clone()
    if depth:
        for j in range(1,6):
            ids=((k==j)&(initial>0)).nonzero().flatten()
            if not len(ids):continue
            def split(z):
                idx=active[ids].long().argsort(dim=1,stable=True)
                values=z[ids].gather(2,idx[:,None].expand_as(z[ids]))
                return values[:,:,j:],values[:,:,:j]
            u,c=split(x)
            h,t=split(q)
            pp,vv,r=stages(u,y[ids],h,c,t,depth)
            stage1[ids]=r.long()
            p[ids],v[ids]=merge(pp+p[ids],vv+v[ids])
    return Code(p.float(),v.float(),rank(p),initial,stage1,k)

@torch.no_grad()
def interval(code,y=None):
    """Untrained control. Derive only signs forced by binary interval bounds."""
    p=code.project
    v=code.values
    degree=torch.ones_like(v[:,:1])
    if y is not None:
        cov=y.mT@y/y.size(1)
        group=cov*(cov.abs()>.99999)
        degree=group.abs().sum(2)[:,None]
        p=group@p
    known=torch.zeros_like(v)
    for _ in range(p.size(1)):
        residual=v-(known/degree)@p
        slack=((1-known.abs())/degree)@p.abs()
        narrow=residual.abs()-slack
        forced=(narrow[:,:,None]+2*p.abs()[:,None]>1e-4)
        rhs=residual.sign()[:,:,None]*p.sign()[:,None]
        votes=(forced*rhs).sum(3)
        new=torch.where(known==0,votes.sign(),known)
        if torch.equal(new,known):break
        known=new
    return known
