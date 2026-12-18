"""Autonomous stream. No imports of benchmark owners. Each verified endpoint becomes training evidence."""
from discovery.plastic_foundation import Plastic as Stream,torch
from discovery.associative import experiences
from forma.paths import *
import time
D=HOME/"results/continuity-v2/plastic"
P=STATE/"continuity-v2/plastic"
def produce(n,stage,count=8):
    # New random environments each call. Hidden computations only produce final labels.
    if stage%4==0:return experiences(n,k=count)
    x=torch.randint(2,(n,32+count,12))*2.-1
    x=x.gather(2,torch.rand(n,12).argsort(1)[:,None].expand_as(x))
    if stage%4==1:
        z=x[:,:,:8]
        for j in range(3):
            dst=z.gather(2,torch.rand(n,8).argsort(1)[:,None].expand_as(z))
            gate=x[:,:,[8+j]]
            z=torch.where(gate>0,dst,z)
        z=z.gather(2,torch.rand(n,8).argsort(1)[:,None].expand_as(z))
    elif stage%4==2:
        z=torch.randint(2,(n,1,8)).expand(-1,32+count,-1)*2.-1
        table=torch.randint(10,(n,4,8))
        for t in x.split(2,-1):
            idx=((t>0).long()@torch.tensor([1,2]))
            z=torch.cat([z,t],2).gather(2,table[torch.arange(n)[:,None],idx])
    else:
        z=x[:,:,:8]
        for j in range(4):
            cols=z.gather(2,torch.randint(8,(n,1,8)).expand_as(z))
            z=torch.where(torch.rand(n,1,8)<.2,(cols+z+x[:,:,[j+8]]).sign(),z)
    x=x.gather(2,torch.rand(n,12).argsort(1)[:,None].expand_as(x))
    return x[:,:32],z[:,:32],x[:,32:],z[:,32:]
def train():
    torch.set_num_threads(2)
    torch.manual_seed(23577)
    machine=Stream()
    records=[]
    seal(D/"protocol.json",dict(files=[sha(__file__),sha(HOME/"discovery/plastic_foundation.py"),sha(HOME/"discovery/continual_core.py"),sha(STATE/"experience/partner.pt")],
       stages=8,n=160,step=12,goal="Lower anchor log loss without losing any prior exact anchor vector. All proposed updates retained in log."))
    start=time.monotonic()
    for j in range(8):
        batch=(produce(12,j)for _ in range(160))
        check=produce(6,j)
        r=machine.advance(batch,check)
        path=P/f"step-{j}.pt"
        machine.save(path)
        machine=Stream.load(path)
        print(j,r,round(time.monotonic()-start,1),flush=True)
        records.append(dict(version=sha(path),**r))
        seal(D/f"step-{j}.json",records[-1])
    seal(D/"log.json",records)
if __name__=="__main__":train()
