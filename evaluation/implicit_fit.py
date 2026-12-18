"""Train reliability and learn from successive action outcomes without an analytic decoder."""
from discovery.general_memory import learned,torch,record
from discovery.implicit_coordinates import Implicit,F
from discovery.orthogonal_evidence import Evidence,store,restore
from discovery.emergent_field import random_circuits
from discovery.coordinate_practice import draw,KINDS
from discovery.latent_judge import random_targets
from forma.paths import *
import io,time
D=HOME/"results/coordinate-v1/implicit"
P=STATE/"coordinate-v1/implicit"

def episode(j,b=32):
    i=j%11
    x,z,q,y=draw(KINDS[i],b*2)if i<8 else random_circuits(b*2,i-8)
    valid=~(x[:,:,None]==q[:,None]).all(3).any((1,2))
    x,z,q,y=[t[valid][:b]for t in (x,z,q,y)]
    require(len(x)==b,"unique public cues")
    return x,z,q,y

def make():
    m=learned()
    return Implicit(m.core,m.field)
def net():
    m=make()
    file=P/"trust.pt"
    require(sha(file)==read(D/"trust.json")["sha"],"trust checkpoint")
    m.trust.load_state_dict(torch.load(file,map_location="cpu",weights_only=True))
    return m.eval()
def gate(j=7):
    file=P/f"step-{j}.pt"
    require(sha(file)==read(D/"log.json")[j]["sha"],"evidence checkpoint")
    return restore(file)
def fit():
    torch.set_num_threads(3)
    torch.manual_seed(897471)
    m=make()
    seal(D/"protocol.json",dict(files=[sha(v) for v in (__file__,HOME/"discovery/implicit_coordinates.py",
        HOME/"discovery/orthogonal_evidence.py",HOME/"discovery/latent_coordinates.py",HOME/"discovery/emergent_field.py",
        HOME/"discovery/coordinate_practice.py",HOME/"discovery/latent_judge.py",HOME/"discovery/coordinate_network.py")],
        seed=897471,calibration=264*32,online=264*32,stages=8,goal="Use the final gate and reliability weights. No analytic decoder or rule search."))
    start=time.monotonic()
    data=[]
    for j in range(264):
        x,z,q,y=episode(j)
        a,b,h=m.infer(x,z,q)
        labels=torch.stack([(v*y>0).all(2)for v in (a,b)],2).float()
        data.append((h.flatten(0,1),labels.flatten(0,1)))
    h,targets=[torch.cat(items)for items in zip(*data)]
    opt=torch.optim.AdamW(m.trust.parameters(),lr=.004)
    for i in range(1800):
        ids=torch.randint(len(h),(256,))
        loss=F.binary_cross_entropy_with_logits(m.trust(h[ids]),targets[ids])
        opt.zero_grad()
        loss.backward()
        opt.step()
    file=P/"trust.pt"
    buf=io.BytesIO()
    torch.save(m.trust.state_dict(),buf)
    atomic(file,buf.getvalue())
    seal(D/"trust.json",dict(sha=sha(file)))
    print("calibrated",round(time.monotonic()-start,1),flush=True)
    m.eval()
    evidence=Evidence()
    log=[]
    for stage in range(8):
        batch=[]
        for j in range(33):
            x,z,q,y=episode(j)
            r=random_targets(torch.cat([z,y],1))
            _,info,_=m.proposals(x,z,r[:,:32],q)
            batch.append(record(info,r[:,32:]))
        change=evidence.update(tuple(torch.cat(t)for t in zip(*batch)))
        path=P/f"step-{stage}.pt"
        store(evidence,path)
        evidence=restore(path)
        log.append(dict(sha=sha(path),**change))
        print(stage,change,round(time.monotonic()-start,1),flush=True)
    seal(D/"log.json",log)
if __name__=="__main__":fit()
