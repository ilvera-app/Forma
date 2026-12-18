"""Interleave independent practice environments with new signed nonlinear circuits."""
from discovery.interaction_stream import InteractionStream as Stream,torch
from evaluation.plastic_fit import produce
from forma.paths import *
import time
D=HOME/"results/continuity-v2/interactions"
P=STATE/"continuity-v2/interactions"

def practice(b,j):
    if j%2:return produce(b,j//2)
    d=12
    x=torch.randint(2,(b,40,d))*2.-1
    def draw(src):
        return src.gather(2,torch.randint(src.size(2),(b,1,8)).expand(-1,40,-1))
    u,v,w=draw(x),draw(x),draw(x)
    s=torch.randint(2,(b,1,8))*2.-1
    p=torch.rand(b,1,8)
    kind=j//2
    if kind==0:y=torch.where(p<.65,u*v,s*u)
    elif kind==1:y=torch.where(p<.6,u*v,(u+v+w).sign())
    elif kind==2:y=torch.where(p<.45,u*v,torch.where(w>0,v,u))
    else:y=torch.where(p<.45,u*v,torch.where(p<.7,u*v*w,u))
    y=y*s
    return x[:,:32],y[:,:32],x[:,32:],y[:,32:]

def train():
    torch.set_num_threads(2)
    torch.manual_seed(89317)
    m=Stream()
    records=[]
    seal(D/"protocol.json",dict(files=[sha(__file__),sha(HOME/"evaluation/plastic_fit.py"),
        sha(HOME/"discovery/interaction_stream.py"),sha(HOME/"discovery/plastic_foundation.py"),
        sha(HOME/"discovery/continual_core.py"),sha(STATE/"experience/partner.pt")],
        seed=89317,stages=8,n=120,step=12,goal="Rehearse. Improve log loss. Veto any lost exact anchor. Always use last state."))
    start=time.monotonic()
    for j in range(8):
        path=P/f"step-{j}.pt"
        r=m.observe((practice(12,j)for _ in range(120)),practice(8,j),path)
        m=Stream.load(path)
        print(j,r,round(time.monotonic()-start,1),flush=True)
        records.append(dict(version=sha(path),**r))
        seal(D/f"step-{j}.json",records[-1])
    seal(D/"log.json",records)
if __name__=="__main__":train()
