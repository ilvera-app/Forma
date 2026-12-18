"""Independent online learning of when updated predictions justify changing a decision."""
from evaluation.coordinate_fit import D as ROOT,P as STATE_ROOT,checkpoint,prior
from evaluation.emergent_fit import load as field
from evaluation.coordinate_judge_fit import load as judge
from discovery.coordinate_policy import Coordinates
from discovery.coordinate_stream import Stream,Experience,record,torch
from discovery.coordinate_practice import KINDS,draw
from discovery.emergent_field import random_circuits
from discovery.latent_judge import random_targets
from forma.paths import *
import time
D=ROOT/"stream"
P=STATE_ROOT/"stream"

def model():
    return Experience(Coordinates(prior(),checkpoint(1800),judge(3200)),field(2400)).eval()

def observe(m,j,b=32):
    # Draw environments without filtering on the number of acceptable actions.
    i=j%11
    x,z,q,y=draw(KINDS[i],b*2)if i<8 else random_circuits(b*2,i-8)
    distinct=~(x[:,:,None]==q[:,None]).all(3).any((1,2))
    x,z,q,y=(t[distinct][:b]for t in (x,z,q,y))
    require(len(x)==b,"insufficient unique held-out measurements")
    votes=random_targets(torch.cat([z,y],1))
    v=m.features(x,z,votes[:,:32],q)
    return record(v,votes[:,32:])

def train():
    torch.set_num_threads(3)
    torch.manual_seed(3198517)
    m=model()
    stream=Stream()
    files=[sha(v) for v in (__file__,HOME/"discovery/coordinate_stream.py",HOME/"discovery/emergent_field.py",
        HOME/"discovery/latent_judge.py",HOME/"discovery/coordinate_practice.py",ROOT/"adaptive/2400.json",
        ROOT/"reader-1800.json",ROOT/"judge-3200.json")]
    seal(D/"protocol.json",dict(files=files,stages=8,seed=3198517,batch=32,training_batches=33,guard_batches=11,
        goal="Student keeps learning after a veto. Admit cumulative gains with zero lost wins on separately retained decisions. Last deployment only."))
    start=time.monotonic()
    log=[]
    for i in range(8):
        training=stream.combine([observe(m,j)for j in range(33)])
        guard=stream.combine([observe(m,j)for j in range(11)])
        entry=stream.update(training,guard)
        path=P/f"step-{i}.pt"
        stream.save(path)
        stream=Stream.load(path)
        log.append(dict(sha=sha(path),**entry))
        seal(D/f"step-{i}.json",log[-1])
        print(i,entry,round(time.monotonic()-start,1),flush=True)
    seal(D/"log.json",log)
if __name__=="__main__":train()
