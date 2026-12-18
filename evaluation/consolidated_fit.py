"""Interleave independent practice environments with new signed nonlinear circuits."""
from discovery.consolidated_stream import Consolidated as Stream,torch
from evaluation.interaction_fit import practice
from evaluation.plastic_fit import produce
from forma.paths import *
import time
D=HOME/"results/continuity-v2/consolidated"
P=STATE/"continuity-v2/consolidated"

def train():
    torch.set_num_threads(2)
    torch.manual_seed(89317)
    m=Stream()
    records=[]
    seal(D/"protocol.json",dict(files=[sha(__file__),sha(HOME/"evaluation/interaction_fit.py"),sha(HOME/"discovery/consolidated_stream.py"),sha(HOME/"evaluation/plastic_fit.py"),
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
