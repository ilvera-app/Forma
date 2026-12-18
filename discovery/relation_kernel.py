"""Learn a geometry for rows from observed symbol distributions.

All heads attend to every support row. No order of interaction is specified.
The only observations supplied to the metric are the raw incidence tables of
symbol pairs. No input product is correlated with the answer.
"""
import torch
from torch import nn
from .adaptive_basis import AdaptiveBasis


def joint(x,y):
    # Signed observations encoded as the four frequencies of symbol pairs.
    p=(x+1)*.5
    q=(y+1)*.5
    both=p.mT@q/x.size(1)
    left=p.mean(1)[:,:,None]-both
    right=q.mean(1)[:,None]-both
    return torch.stack([both,left,right,1-both-left-right],-1)


class AttentionStep(nn.Module):
    def __init__(self,width=8):
        super().__init__()
        self.encode=nn.Sequential(nn.Linear(4,16),nn.SiLU(),nn.Linear(16,width))
        self.response=nn.Sequential(nn.Linear(4,16),nn.SiLU(),nn.Linear(16,width))
        self.curve=nn.Sequential(nn.Linear(4*width,24),nn.SiLU(),nn.Linear(24,2*width))
        self.readout=nn.Sequential(nn.Linear(3*width+1,32),nn.SiLU(),nn.Linear(32,1))

    def forward(self,neighbors,observed,x,z,q,state,before):
        # Information from the other columns reaches this column before it votes.
        rel=self.encode(neighbors)
        memory=torch.cat([rel.mean(2),rel.amax(2)],-1)
        local=self.response(observed).transpose(1,2)
        b,c,d,w=local.shape
        update=self.curve(torch.cat((memory[:,None].expand(-1,c,-1,-1),local,state),-1))
        gate,code=update.chunk(2,-1)
        state=state+code.tanh()
        metric=(gate*state).transpose(2,3).reshape(b,c*w,d)
        keys=x.mT[:,None]*metric[:,:,:,None]
        # Closeness and its sign are both learned. Processing is dense and differentiable.
        affinity=(q[:,None]@keys).reshape(b,c,w,q.size(1),-1)
        weights=affinity.softmax(-1)
        signal=(weights@z.mT[:,:,None,:,None]).squeeze(-1)
        info=torch.cat((signal,weights.amax(-1),weights.square().sum(-1)),2).permute(0,3,1,2)
        value=self.readout(torch.cat([info,before[:,:,:,None]],-1)).squeeze(-1)
        return state,value


class RelationKernel(nn.Module):
    def __init__(self,depth):
        super().__init__()
        self.layers=nn.ModuleList(AttentionStep()for _ in range(depth))

    def extend(self):
        self.layers.append(AttentionStep())

    def forward(self,x,z,q,*,detach_before=0,erase_latent=False,trace=False):
        b,n,d=x.shape
        c=z.size(-1)
        neighbors=joint(x,x)
        observed=joint(x,z)
        state=x.new_zeros(b,c,d,8)
        out=x.new_zeros(b,q.size(1),c)
        codes=[]
        values=[]
        for i,layer in enumerate(self.layers):
            if erase_latent:state=torch.zeros_like(state)
            if detach_before==i and i:state,out=state.detach(),out.detach()
            state,delta=layer(neighbors,observed,x,z,q,state,out)
            out=out+delta
            if trace:
                values.append(out)
                codes.append(state)
        return (values,codes)if trace else out


class MetricStream(AdaptiveBasis):
    def __init__(self,seed=184071,max_depth=5,initial=2,grow=True,reuse=True):
        super().__init__(seed,max_depth,initial,grow,reuse)
        with torch.random.fork_rng(devices=[]):
            torch.manual_seed(seed)
            self.net=RelationKernel(initial)
        self.optimizer=self._optimizer()
