"""Continue the actual tested runtime. No grade files or owners in the training path."""
from discovery.coordinate_runtime import NeuralMemory,torch
from discovery.latent_judge import random_targets
from evaluation.implicit_fit import episode
from forma.paths import *
import time
D=HOME/"results/coordinate-v1/continuation"
P=STATE/"coordinate-v1/continuation"

def train():
    torch.set_num_threads(3)
    seed=2743642
    torch.manual_seed(seed)
    seal(D/"protocol.json",dict(files=[sha(f)for f in (__file__,HOME/"discovery/coordinate_runtime.py",
        HOME/"discovery/implicit_coordinates.py",HOME/"discovery/orthogonal_evidence.py",HOME/"evaluation/implicit_fit.py",
        D.parent/"implicit/log.json")],seed=seed,stages=8,batches=33,size=32,goal="Continue from update 8 to 16 with fresh practice. No action labels from the evaluation panel."))
    runtime=NeuralMemory()
    log=[]
    start=time.monotonic()
    for i in range(8,16):
        data=[]
        path=P/f"step-{i}.pt"
        require(not path.exists(),"snapshot already exists")
        runtime.path=path
        for j in range(33):
            x,z,q,y=episode(j)
            r=random_targets(torch.cat([z,y],1))
            data.append(runtime.observe(x,z,r[:,:32],q,r[:,32:]))
        totals={k:sum(r[k]for r in data)for k in ("support","conflicts","previous_errors","added_mass")}
        runtime=NeuralMemory(path)
        v=dict(stage=i+1,seen=int(runtime.memory.counts[0]),sha=sha(path),rank_left=data[-1]["free"],**totals)
        require(v["seen"]==1056*(i+1),"continuation dropped observations")
        seal(D/f"step-{i}.json",v)
        log.append(v)
        print(i,totals,round(time.monotonic()-start,1),flush=True)
    seal(D/"log.json",log)
if __name__=="__main__":train()
