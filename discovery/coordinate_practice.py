"""Independent environments for learning to decode distributed coordinates."""
import torch
from .transport_field import practice as switching
from .associative import experiences

def permute(z):
    return z.gather(2,torch.rand(len(z),z.size(-1)).argsort(1)[:,None].expand_as(z))

def signs(*shape):
    return torch.randint(2,shape)*2.-1

KINDS=("sensor","differential","exchange","mix","logical","grouped","register","aggregate")

def draw(kind,b,n=32,k=8):
    if kind=="mix":return switching(b,n=n,k=k)
    if kind=="logical":return experiences(b,n=n,k=k)
    x=signs(b,n+k,12)
    if kind in ("sensor","differential"):
        # Independent sensor gains and offsets. No two-operand word operations.
        gain=torch.randint(1,14,(b,1,12))
        if kind=="sensor":
            v=((x>0)*gain).sum(2)+torch.randint(0,37,(b,1))
        else:
            v=((x>0)*gain*signs(b,1,12)).sum(2)+torch.randint(-13,13,(b,1))
        z=((v.long()[:,:,None]>>torch.arange(8))&1)*2.-1
    elif kind=="exchange":
        z=x[:,:,:8]
        order=torch.rand(b,8).argsort(1)
        for j in range(4):
            dest=(torch.arange(8)[None]^torch.randint(1,8,(b,1))).gather(1,order)
            u=order.argsort(1).gather(1,dest)
            z=torch.where(x[:,:,[j+8]]>0,z.gather(2,u[:,None].expand_as(z)),z)
    elif kind=="grouped":
        z=x[:,:,:8]
        for j in range(4):
            route=torch.rand(b,4).argsort(1)
            u=torch.cat([route,route+4],1)
            w=z.gather(2,u[:,None].expand_as(z))
            z=torch.where(x[:,:,[j+8]]>0,w,z)
    elif kind=="register":
        z=signs(b,1,8).expand(-1,n+k,-1)
        net=torch.randint(10,(b,4,8))
        for t in x.split(2,2):
            idx=(t>0).long()@torch.tensor([1,2])
            z=torch.cat([z,t],2).gather(2,net[torch.arange(b)[:,None],idx])
    elif kind=="aggregate":
        group=torch.nn.functional.one_hot(torch.randint(4,(b,12)),4).float()
        gain=(x>0).float()@group
        z=torch.cat([(gain%2)*2.-1,(gain>=2)*2.-1],2)
    else:raise ValueError(kind)
    x=permute(x)
    z=permute(z)*signs(b,1,8)
    return x[:,:n],z[:,:n],x[:,n:],z[:,n:]
