"""Learn higher-order shared signs from demonstrations. No environment callback."""
import numpy as np
from itertools import combinations
from .inductive_revision import PartialMind,STATES,torch

def basis(n,degree):
    return np.array([np.isin(np.arange(n),c) for d in range(1,degree+1)
                     for c in combinations(range(n),d)],dtype=float).T

def embed(a,b):
    return 1-2*(((a<0).astype(float)@b)%2)

X=basis(12,3)
Z=basis(8,4)
GRID=embed(STATES,Z)
def interactions(x,z,q):
    # A product of output signs can be predictable even if none of its factors are.
    a,b,u=embed(x,X),embed(z,Z),embed(q,X)
    a=np.c_[np.ones(len(a)),a]
    u=np.c_[np.ones(len(u)),u]
    c=a.T@b
    best=np.argmax(abs(c),0)
    signed=c[best,np.arange(len(best))]
    # Description cost of searching many products. Keep only strong agreements.
    margin=np.maximum(0,(abs(signed)-len(a)+6)/2)
    margin[Z.sum(0)==1]=0
    return (u[:,best]*(np.sign(signed)*margin))@GRID.T

class Spectrum(PartialMind):
    def infer(self,data):
        self.data=data
        return super().infer(data)
    @torch.no_grad()
    def compare(self,x,z,r,q):
        base=self.batch(x,z,r,q)
        net=self.heads["decision"]
        old,e,_=net(*self.data)
        a,b=self.data[3].unbind(-1)
        val=(.75*a+.25*b).prod(-1).clamp(1e-6,1-1e-6)
        value=torch.sigmoid(torch.logit(val)+net.judge(torch.cat([a,b,abs(a-b)],-1)).squeeze(-1))
        output={"previous":[(int(t[0]["decision"][0]),t[0]["decision"][1])for t in base]}
        adj=torch.tensor(np.stack([interactions(i,j,k)for i,j,k in zip(x,z,q)]),dtype=e.dtype)
        t=e+adj
        def utility(v):
            return torch.logit((v.softmax(-1)*value[:,None]).sum(2).clamp(1e-6,1-1e-6))
        score=old+(utility(t)-utility(e))
        output["spectral"]=[(int(u.argmax()),STATES[v.argmax(1).numpy()])for u,v in zip(score,t)]
        return output
