"""Replay the exact training stream with predetermined capacity or no feature reuse."""
from evaluation.lifetime_stream import D,P,records,SEED,STAGES,STEPS
from discovery.adaptive_basis import AdaptiveBasis
from discovery.learning_engine import _identity,LearningEngine
from forma.paths import *
import torch,sys,time

def train(arm):
    require(arm in ("static","single","separate"),"arm")
    torch.set_num_threads(2)
    torch.manual_seed(SEED)
    log=read(D/"log.json")
    depth=log[-1]["depth"]
    m=AdaptiveBasis(initial=depth if arm=="static"else 1,grow=False,reuse=arm!="separate")
    seal(D/arm/"protocol.json",dict(files=[sha(__file__),sha(HOME/"evaluation/lifetime_stream.py"),
        sha(HOME/"discovery/adaptive_basis.py"),sha(D/"log.json")],settings=m.settings,arm=arm,
        goal="Match data, elapsed update count, replay RNG and masking. Report last checkpoint."))
    start=time.monotonic()
    for stage in range(STAGES):
        for j in range(STEPS):
            x,z,r=records(stage,j)
            ids=[i for i,t in enumerate(x)
                 if int(_identity(t)[:4],16)%8!=0 or len(t.unique(dim=0))<40]
            if ids:m.update(x[ids],z[ids])
            if arm=="separate"and m.step in log[-1]["born"]:
                m._expand()
        source=P/f"stage-{stage}.pt"
        require(sha(source)==log[stage]["snapshot"],"training lock")
        reference=LearningEngine(source).student
        require(m.worlds==reference.worlds and m.step==reference.step and
            torch.equal(m.rng.get_state(),reference.rng.get_state()),"exposure drift")
        require(all(torch.equal(a,b)for pair,other in zip(m.replay,reference.replay,strict=True)
             for a,b in zip(pair,other,strict=True)),"replay drift")
        print(arm,stage,round(time.monotonic()-start,1),flush=True)
    file=P/arm/"last.pt"
    m.save(file)
    seal(D/arm/"last.json",dict(sha=sha(file),updates=m.step,worlds=m.worlds,depth=len(m.net.layers)))
if __name__=="__main__":train(sys.argv[1])
