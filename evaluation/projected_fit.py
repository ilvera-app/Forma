"""Autonomous stream alternating flat, recurrent, and compositional environments."""
from discovery.projected_stream import Projected as Living,torch
from evaluation.living_fit import incoming
from forma.paths import *
import time
D=HOME/"results/continuity-v2/projected"
P=STATE/"continuity-v2/projected"

def train():
    torch.set_num_threads(2)
    torch.manual_seed(972191)
    m=Living()
    files=[HOME/"discovery"/(f+".py")for f in ("living_foundation","interaction_stream","continual_core","plastic_foundation","associative")]
    seal(D/"protocol.json",dict(files=[sha(f)for f in [__file__,HOME/"evaluation/living_fit.py",HOME/"discovery/projected_stream.py",*files,HOME/"evaluation/interaction_fit.py",
        HOME/"evaluation/plastic_fit.py",STATE/"experience/partner.pt"]],seed=972191,n=100,step=12,stages=12,
        goal="Veto lost exact anchor outcomes or non-improvement. Projected optimization on anchors. Use final state after all events."))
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
