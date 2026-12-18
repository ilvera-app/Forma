from discovery.emergent_field import Emergent,random_circuits,F,torch
from discovery.coordinate_practice import draw,KINDS
from evaluation.coordinate_fit import prior,D as ROOT,P as STATE_ROOT
from forma.paths import *
import io,time
D=ROOT/"adaptive"
P=STATE_ROOT/"adaptive"
def incoming(j,b):
    if j%5<3:return random_circuits(b,j%5)
    return draw(KINDS[(j//5*2+j%5-3)%len(KINDS)],b)
def load(step):
    f=P/f"{step}.pt"
    require(sha(f)==read(D/f"{step}.json")["sha"],"checkpoint")
    m=Emergent()
    m.load_state_dict(torch.load(f,map_location="cpu",weights_only=True)["net"])
    return m.eval()
def fit():
    torch.set_num_threads(2)
    torch.manual_seed(849742)
    m=Emergent()
    e=prior().encoder
    opt=torch.optim.AdamW(m.parameters(),lr=.004)
    total=2400
    schedule=torch.optim.lr_scheduler.CosineAnnealingLR(opt,total,eta_min=.0004)
    seal(D/"protocol.json",dict(files=[sha(v) for v in (__file__,HOME/"discovery/emergent_field.py",
        HOME/"discovery/coordinate_practice.py",STATE/"experience/partner.pt")],
        seed=849742,batch=12,total=total,steps=4,goal="Use the last checkpoint. Measure observed final effects only."))
    start=time.monotonic()
    value=0.
    for j in range(total+1):
        if j in (0,100,400,1200,2400):
            buf=io.BytesIO()
            torch.save(dict(net=m.state_dict(),opt=opt.state_dict(),step=j,schedule=schedule.state_dict(),rng=torch.get_rng_state()),buf)
            f=P/f"{j}.pt"
            atomic(f,buf.getvalue())
            seal(D/f"{j}.json",dict(sha=sha(f),seen=j*12))
            print(j,round(value/max(1,j),4),round(time.monotonic()-start,1),flush=True)
        if j==total:break
        x,y,q,z=incoming(j,12)
        with torch.no_grad():base=e(x,y,q)
        v=m(x,y,q,base)
        loss=F.softplus(-v*z).mean()
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(),1.)
        opt.step()
        schedule.step()
        value+=float(loss.detach())
if __name__=="__main__":fit()
