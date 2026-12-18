"""Train only on independent generated measurements. No evaluator or benchmark imports."""
from discovery.coordinate_practice import KINDS,draw
from discovery.coordinate_network import Reader,discover,F,torch
from discovery.reliability import Partner
from forma.paths import *
import io,time

D=HOME/"results/coordinate-v1"
P=STATE/"coordinate-v1"

def prior():
    f=STATE/"experience/partner.pt"
    require(sha(f)==read(HOME/"results/experience/partner.json")["sha"],"previous weights")
    m=Partner()
    m.load_state_dict(torch.load(f,map_location="cpu",weights_only=True))
    return m.requires_grad_(False).eval()

def checkpoint(step):
    f=P/f"reader-{step}.pt"
    require(sha(f)==read(D/f"reader-{step}.json")["sha"],"reader")
    m=Reader()
    m.load_state_dict(torch.load(f,map_location="cpu",weights_only=True)["net"])
    return m.eval()

def fit():
    torch.set_num_threads(2)
    torch.manual_seed(531991)
    m=Reader()
    e=prior().encoder
    opt=torch.optim.AdamW(m.parameters(),lr=.004)
    total=1800
    schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,total,eta_min=.0004)
    files=[sha(v) for v in (__file__,HOME/"discovery/coordinate_practice.py",HOME/"discovery/coordinate_network.py",
        HOME/"discovery/latent_coordinates.py",STATE/"experience/partner.pt")]
    seal(D/"reader-plan.json",dict(files=files,steps=total,batch=16,seed=531991,kinds=KINDS,
        policy="Fixed final weights. Supervised using observed effect vectors only. No selection on independent scores."))
    start=time.monotonic()
    value=0.
    for j in range(total+1):
        if j in (0,100,300,800,total):
            buf=io.BytesIO()
            torch.save(dict(net=m.state_dict(),optimizer=opt.state_dict(),scheduler=schedule.state_dict(),rng=torch.get_rng_state()),buf)
            f=P/f"reader-{j}.pt"
            atomic(f,buf.getvalue())
            seal(D/f"reader-{j}.json",dict(sha=sha(f),exposures=j*16))
            print(j,round(value/max(1,j),4),round(time.monotonic()-start,1),flush=True)
        if j==total:break
        x,y,q,z=draw(KINDS[j%len(KINDS)],16)
        with torch.no_grad():
            code=discover(x,y,q)
            base=e(x,y,q)
        # All earlier components of the teacher vector are observed outputs in
        # practice. The autoregressive decoder uses only its own forecasts at inference.
        v=m(code,y,base,z)
        loss=F.softplus(-v*z).mean()
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(),1.)
        opt.step()
        schedule.step()
        value+=float(loss.detach())
if __name__=="__main__":fit()
