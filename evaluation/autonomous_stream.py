"""Autonomous stream of completed records. The engine is never told the hidden phase."""
from discovery.autonomous_learning import Learner as LearningEngine
from discovery.latent_judge import random_targets
from forma.paths import *
import torch,time

D=HOME/"results/basis-stream/autonomous"
P=STATE/"basis-stream/autonomous"
SEED=28084917
STAGES=8
STEPS=120

def records(stage,index,n=12,d=12,c=8):
    # Generate independent worlds from stochastic binary transducers. Only
    # observations enter the engine. All intermediate gates are private.
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(SEED+index*17+stage*100003)
        x=torch.randint(2,(n,40,d))*2.-1
        z=x
        group=stage%4
        for layer in range(1+group%2):
            width=2+group//2
            inputs=torch.randint(z.size(-1),(n,1,c*width))
            v=z.gather(2,inputs.expand(-1,40,-1)).reshape(n,40,c,width)
            key=(v>0).long()@(1<<torch.arange(width))
            slots=torch.rand(n,c,2**width).argsort(2)
            quota=torch.randint(1,2**width,(n,c,1))
            table=(slots<quota)*2.-1
            state=table[torch.arange(n)[:,None,None],torch.arange(c),key]
            z=torch.cat([state,x],2)
        return x,state,random_targets(state)

def train():
    torch.set_num_threads(2)
    torch.manual_seed(SEED)
    files=[sha(q) for q in (__file__,HOME/"discovery/autonomous_learning.py",HOME/"discovery/adaptive_basis.py",HOME/"discovery/learning_engine.py",
           HOME/"discovery/online_basis.py",HOME/"discovery/growing_basis.py",HOME/"discovery/basis_policy.py")]
    seal(D/"protocol.json",dict(files=files,stages=STAGES,steps=STEPS,seed=SEED,
        goal="Train the representation on completed records, check deployment each stage. Require lower held-out effect loss, more exact vectors. Separately require action gains and no lost checked action. Separate blind evaluation."))
    f=P/"current.pt"
    require(not f.exists(),"preserve previous lifetime")
    m=LearningEngine(f,interval=STEPS)
    log=[]
    start=time.monotonic()
    for stage in range(STAGES):
        # Disjoint release checks. No rehearsal on these rows.
        x,z,r=records(stage,9000,36)
        rows=[i for i in range(len(x)) if len(x[i].unique(dim=0))==40][:20]
        require(len(rows)==20,"too few distinct checks")
        m.observe(x[rows],z[rows],r[rows],check=True)
        for event in m.run((records(stage,j)for j in range(STEPS)),save_every=40):
            pass
        before=m.student.predict(x[:3,:32],z[:3,:32],x[:3,32:])
        m=LearningEngine(f)
        require(torch.equal(before,m.student.predict(x[:3,:32],z[:3,:32],x[:3,32:])),"restart")
        path=P/f"stage-{stage}.pt"
        atomic(path,f.read_bytes())
        v=dict(stage=stage+1,snapshot=sha(path),seen=m.student.worlds,born=m.student.born.copy(),**m.log[-1])
        original=read(D.parent/"lifetime/log.json")[stage]
        require(v["seen"]==original["seen"] and v["checks"]==original["checks"],"different exposure")
        seal(D/f"stage-{stage}.json",v)
        log.append(v)
        print(stage,v["seen"],v["depth"],v["checks"],v["accepted"],v["before"],v["proposed"],v["actions_lost"],round(time.monotonic()-start,1),flush=True)
    seal(D/"log.json",log)
if __name__=="__main__":train()
