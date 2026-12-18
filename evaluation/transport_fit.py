from discovery.transport_field import Transport,practice,torch,F
from forma.paths import *
import io,time
D=HOME/"results/continuity-v2/transport"
P=STATE/"continuity-v2/transport"

def fit():
    torch.set_num_threads(3)
    torch.manual_seed(93118)
    net=Transport()
    opt=torch.optim.AdamW(net.parameters(),lr=.004)
    total=2200
    size=12
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,total,eta_min=.0004)
    seal(D/"protocol.json",dict(files=[sha(__file__),sha(HOME/"discovery/transport_field.py")],
             total=total,batch=size,seed=93118,loss="final binary consequences only"))
    start=time.monotonic()
    n=0
    for j in range(total+1):
        if j in (0,100,400,1100,2200):
            buf=io.BytesIO()
            torch.save(dict(net=net.state_dict(),opt=opt.state_dict(),schedule=sched.state_dict(),
                step=j,rng=torch.get_rng_state()),buf)
            p=P/f"{j}.pt"
            atomic(p,buf.getvalue())
            seal(D/f"{j}.json",dict(sha=sha(p),worlds=j*size))
            print(j,round(time.monotonic()-start,1),round(n/max(1,j),4),flush=True)
        if j==total:break
        x,y,q,target=practice(size)
        pred=net(x,y,q)
        loss=F.softplus(-target*pred).mean()
        n+=float(loss.detach())
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
        opt.step()
        sched.step()

def load(j=2200):
    m=Transport()
    p=P/f"{j}.pt"
    require(sha(p)==read(D/f"{j}.json")["sha"],"training")
    m.load_state_dict(torch.load(p,weights_only=True,map_location="cpu")["net"])
    return m.eval()
if __name__=="__main__":fit()
