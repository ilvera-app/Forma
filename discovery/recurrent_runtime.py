"""Frozen prediction and a bounded alternative to dense eight-bit state scoring."""
import numpy as np
import torch
from scipy.special import expit
from scipy.stats import qmc
from functools import lru_cache
from .recurrent_map import Dynamics,Extractor
from .recurrent_practice import P,D,ROUNDS
from .relation_model import STATES,local,feasible,forecast
from .concept_policy import form,read_logits
from forma.paths import read,sha,require

def restored(arm="active",step=ROUNDS):
    log=read(D/"training.json")["audit"][step-1][arm]
    path=P/f"{arm}-{step}.pt"
    require(sha(path)==log["sha"],"checkpoint")
    m=Dynamics()
    m.load_state_dict(torch.load(path,map_location="cpu",weights_only=True))
    return m.eval()

@lru_cache(None)
def draws(d,k):
    require(k>=2 and k&(k-1)==0,"power of two")
    return qmc.Sobol(d,scramble=True,seed=601).random_base2(k.bit_length()-1)

def particles(x,z,q,logits,k):
    """Eliminate uniquely determined variables. Approximate the remaining integral.
    The number of complete candidates per query never exceeds k.
    """
    a=np.c_[x,np.ones(len(x)),z]
    _,s,r=np.linalg.svd(a,full_matrices=False)
    null=r[s<1e-7]
    h=z.shape[1]
    require(len(x)>=a.shape[1],"insufficient rows for the reduced SVD")
    b=null[:,-h:]
    rhs=-np.c_[q,np.ones(len(q))]@null[:,:-h].T
    # Row reduce the effect side of the identities alongside every query.
    system=np.c_[b,rhs.T]
    pivots=[]
    for j in np.argsort(abs(logits).mean(0)):
        i=len(pivots)
        if i==len(system):break
        row=i+np.argmax(abs(system[i:,j]))
        if abs(system[row,j])<1e-6:continue
        system[[i,row]]=system[[row,i]]
        system[i]/=system[i,j]
        w=system[:,j].copy()
        w[i]=0
        system-=w[:,None]*system[i]
        pivots.append(j)
    free=np.setdiff1d(np.arange(h),pivots)
    all_free=len(free)<=k.bit_length()-1
    n=(1<<len(free))if all_free else k
    v=np.empty((len(q),n,h))
    if all_free:
        v[:,:,free]=2*((np.arange(n)[:,None]>>np.arange(len(free)))&1)-1
    else:
        v[:,:,free]=2*(draws(len(free),k)[None]<expit(logits[:,None,free]))-1
    if pivots:
        mat=system[:len(pivots)]
        v[:,:,pivots]=mat[:,h:].T[:,None]-v[:,:,free]@mat[:,free].T
    bad=(abs(abs(v)-1)>1e-5).any(-1)
    if len(system)>len(pivots):
        bad|=(abs(system[len(pivots):,h:])>1e-6).any(0)[:,None]
    missing=bad.all(1)
    v=np.where(v>0,1.,-1.)
    # A contradiction means the learned identities cannot be trusted for this query.
    if missing.any():
        v[missing]=2*(draws(h,k)[None,:n]<expit(logits[missing,None,:]))-1
    scores=.5*(v*logits[:,None]).sum(2)
    if not all_free:scores-=.5*(v[:,:,free]*logits[:,None,free]).sum(2)
    scores[bad]=-1e8
    scores[missing]=0
    mass=np.exp(scores-scores.max(1,keepdims=True))
    mass/=mass.sum(1,keepdims=True)
    arg=(.5*(v*logits[:,None]).sum(-1)-bad*1e8).argmax(1)
    states=v[np.arange(len(q)),arg]
    return v,mass,states,missing

class Recurrent:
    def __init__(self,controls=False):
        self.features=Extractor()
        self.cores={"active":restored()}
        self.controls=controls
        if controls:
            for tag in ("random","reset"):self.cores[tag]=restored(tag)
            self.cores["first"]=restored("active",1)

    @torch.no_grad()
    def infer(self,x,z,q):
        f,e=self.features.build(x,z,q)
        arms={name:core(f,e)[-1].numpy()for name,core in self.cores.items()}
        if self.controls:
            arms["frozen"]=f[...,0].numpy()
            arms["one"]=self.cores["active"](f,e,steps=1)[0].numpy()
            arms["no_chain"]=self.cores["active"](torch.cat([f[...,:2],torch.zeros_like(f[...,2:4]),f[...,4:]],-1),e)[-1].numpy()
            arms["no_links"]=self.cores["active"](f,torch.zeros_like(e))[-1].numpy()
        return arms,f[...,3].numpy()

    @torch.no_grad()
    def batch(self,x,z,r,q,limit=32):
        for v in (x,z,r,q):require(np.isin(v,[-1,1]).all(),"signed values only")
        require(x.shape[1:]==(32,12)and z.shape==(len(x),32,8)and r.shape==(len(x),32,2)
           and q.shape[0]==len(x)and q.shape[2]==12,"expected 32 demonstrations")
        arms,support=self.infer(x,z,q)
        tz,tr=[torch.tensor(v,dtype=torch.float32)for v in [z,r]]
        base=self.features.base
        context=form(base,tz,tr)
        rows=[{}for _ in x]
        if self.controls or not limit:
            grid=torch.tensor(STATES,dtype=torch.float32).repeat(len(x),1,1)
            rating=read_logits(base,context,grid).sigmoid().numpy()
            for i,(a,b,c,u)in enumerate(zip(x,z,r,q)):
                values=(.75*(local(b,c,STATES)[0]+1)/2+.25*rating[i]).prod(1)
                mask=feasible(a,b,u)
                for name,p in arms.items():
                    rows[i][name]=forecast(p[i],mask,values)
        if limit:
            packets=[particles(a,b,u,s,limit)for a,b,u,s in zip(x,z,q,arms["active"])]
            queries=np.zeros((len(x),q.shape[1]*limit,8))
            for i,(v,*_)in enumerate(packets):
                queries[i,:v.size//8]=v.reshape(-1,8)
            neural=read_logits(base,context,torch.tensor(queries,dtype=torch.float32)).sigmoid().numpy()
            for i,(v,mass,mode,missing)in enumerate(packets):
                u=v.reshape(-1,8)
                uniq,idx=np.unique(u,axis=0,return_inverse=True)
                sparse=(local(z[i],r[i],uniq)[0]+1)/2
                utility=(.75*sparse[idx.reshape(-1)]+.25*neural[i,:len(u)]).prod(1)
                rows[i]["bounded"]=((mass*utility.reshape(mass.shape)).sum(1),mode)
        return rows,support
