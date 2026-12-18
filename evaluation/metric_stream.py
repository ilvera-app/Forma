"""Learn from the identical observation stream without engineered statistics."""
from evaluation.lifetime_stream import D as L,P as Q, records,STAGES,STEPS
from discovery.relation_kernel import MetricStream as GraphStream
from discovery.learning_engine import LearningEngine,_identity
from forma.paths import *
import torch,time

P=Q.parent/"metric"
D=L.parent/"metric"

def train():
    torch.set_num_threads(2)
    m=GraphStream()
    files=[sha(q) for q in (__file__,HOME/"discovery/relation_kernel.py",HOME/"discovery/adaptive_basis.py",
             HOME/"discovery/online_basis.py",HOME/"evaluation/lifetime_stream.py",L/"log.json")]
    require(not (P/"stage-0.pt").exists(),"preserve snapshots")
    seal(D/"protocol.json",dict(files=files,settings=m.settings,steps=STEPS,stages=STAGES,
        goal="Measure whether a learned row geometry using observed pair frequencies can compete with learned feature generators and their hand-designed statistics. Compare last snapshot, same support and replay. No fitting on tests."))
    log=[]
    start=time.monotonic()
    for stage in range(STAGES):
        for j in range(STEPS):
            x,z,_=records(stage,j)
            ids=[i for i,t in enumerate(x)
                 if int(_identity(t)[:4],16)%8!=0 or len(t.unique(dim=0))<40]
            if ids:m.update(x[ids],z[ids])
        ref=Q/f"stage-{stage}.pt"
        require(sha(ref)==read(L/"log.json")[stage]["snapshot"],"training lock")
        reference=LearningEngine(ref).student
        require(m.worlds==reference.worlds and m.step==reference.step and
            torch.equal(m.rng.get_state(),reference.rng.get_state()),"exposure drift")
        require(all(torch.equal(a,b)for pair,other in zip(m.replay,reference.replay,strict=True)
             for a,b in zip(pair,other,strict=True)),"replay drift")
        file=P/f"stage-{stage}.pt"
        m.save(file)
        before=m.predict(x[:3,:32],z[:3,:32],x[:3,32:])
        m=GraphStream.load(file)
        require(torch.equal(before,m.predict(x[:3,:32],z[:3,:32],x[:3,32:])),"restart")
        row=dict(sha=sha(file),updates=m.step,worlds=m.worlds,depth=len(m.net.layers),born=m.born.copy(),
                 recent_loss=m.history[-1])
        log.append(row)
        seal(D/f"stage-{stage}.json",row)
        print(stage,m.worlds,m.step,row["depth"],round(row["recent_loss"],4),round(time.monotonic()-start,1),flush=True)
    seal(D/"log.json",log)
if __name__=="__main__":train()
