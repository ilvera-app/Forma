"""Different sensor populations. No tasks, operator labels, or test data enter practice."""
from discovery.adaptive_basis import AdaptiveBasis as MetricStream
from forma.paths import *
import torch,time

P=STATE/"basis-stream/varied-basis"
D=HOME/"results/basis-stream/varied-basis"
SEED=818185
from evaluation.metric_varied import observe

def train():
    torch.set_num_threads(2)
    m=MetricStream(initial=2)
    files=[sha(q) for q in (__file__,HOME/"evaluation/metric_varied.py",HOME/"discovery/growing_basis.py",HOME/"discovery/adaptive_basis.py",
             HOME/"discovery/online_basis.py")]
    require(not (P/"stage-0.pt").exists(),"preserve snapshots")
    seal(D/"protocol.json",dict(files=files,settings=m.settings,steps=960,seed=SEED,
        goal="Vary redundant and mixed sensors with random rules. Compare endpoint on a new set of matched worlds and shifted mechanisms. No special parity generator in training."))
    log=[]
    start=time.monotonic()
    for stage in range(8):
        for j in range(120):
            x,z=observe(stage*120+j)
            m.update(x,z)
        file=P/f"stage-{stage}.pt"
        m.save(file)
        m=MetricStream.load(file)
        row=dict(sha=sha(file),updates=m.step,worlds=m.worlds,depth=len(m.net.layers),born=m.born.copy(),
                 recent_loss=m.history[-1])
        log.append(row)
        seal(D/f"stage-{stage}.json",row)
        print(stage,m.worlds,m.step,row["depth"],round(row["recent_loss"],4),round(time.monotonic()-start,1),flush=True)
    seal(D/"log.json",log)
if __name__=="__main__":train()
