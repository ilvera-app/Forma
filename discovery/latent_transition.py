"""Time-shared quadratic neural transition. No target-dependent features."""
from .terminal import Dense,nn,torch
class Lifted(nn.Module):
    def __init__(self,n,s,d):
        super().__init__()
        size=s+d
        self.register_buffer("pair",torch.triu_indices(size,size,1))
        self.mix=Dense(n,size+self.pair.size(1),s,1.05)
        self.bias=Dense(n,size,32,.7)
        self.out=Dense(n,32,s,.25)
        self.memory=nn.Parameter(torch.full((n,1,s),.75))
    def forward(self,start,actions):
        z=start
        i,j=self.pair
        for a in actions.unbind(2):
            u=torch.cat([z,a],2)
            v=torch.cat([u,u.index_select(2,i)*u.index_select(2,j)],2)
            t=self.mix(v)+self.out(torch.nn.functional.silu(self.bias(u)))+self.memory*z
            z=t.tanh()
        return t
