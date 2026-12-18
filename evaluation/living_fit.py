"""Autonomous stream alternating flat, recurrent, and compositional environments."""
from discovery.living_foundation import Living,torch
from evaluation.interaction_fit import practice
from forma.paths import *
import time
D=HOME/"results/continuity-v2/living"
P=STATE/"continuity-v2/living"

def incoming(n,j):
    if j%3!=2:return practice(n,j//3*2+j%3)
    # Independent random recurrent binary neural systems. No benchmark families.
    x=torch.randint(2,(n,40,6))*2.-1
    a=torch.randint(2,(n,40,j//3+3,4))*2.-1
    weights=torch.randn(n,10,6)*(torch.rand(n,10,6)<.34)
    z=x
    for cmd in a.unbind(2):
        u=torch.cat([z,cmd],2)
        z=(u.bmm(weights)>0)*2.-1
    return Living.episodes(x,a,z)

def train():
    torch.set_num_threads(2)
    torch.manual_seed(972191)
    m=Living()
    files=[HOME/"discovery"/(f+".py")for f in ("living_foundation","interaction_stream","continual_core","plastic_foundation","associative")]
    seal(D/"protocol.json",dict(files=[sha(f)for f in [__file__,*files,HOME/"evaluation/interaction_fit.py",
        HOME/"evaluation/plastic_fit.py",STATE/"experience/partner.pt"]],seed=972191,n=100,step=12,stages=12,
        goal="Veto lost exact anchor outcomes or non-improvement. No anchor gradients. Use final state after all events."))
    records=[]
    start=time.monotonic()
    for j in range(12):
        path=P/f"step-{j}.pt"
        x,z,q,y=incoming(32,j)
        u=torch.cat([x,q],1)
        keep=~(u[:,:,None]==u[:,None]).all(-1).tril(-1).any((1,2))
        guard=tuple(t[keep][:12]for t in (x,z,q,y))
        require(len(guard[0])==12,"insufficient checks")
        r=m.observe((incoming(12,j)for _ in range(100)),guard,path)
        m=Living.load(path)
        print(j,r,round(time.monotonic()-start,1),flush=True)
        records.append(dict(version=sha(path),**r))
        seal(D/f"step-{j}.json",records[-1])
    seal(D/"log.json",records)
if __name__=="__main__":train()
