from discovery.endpoint_net import *
from forma.paths import *
import io,time
P=STATE/"terminal/meta"
D=HOME/"results/terminal/meta"
if __name__=="__main__":
    torch.manual_seed(41472)
    torch.set_num_threads(3)
    m=Endpoints()
    opt=torch.optim.AdamW(m.parameters(),lr=.004)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,3000,eta_min=.0004)
    seal(D/"corrected.json",dict(files=[sha(__file__),sha(HOME/"discovery/endpoint_net.py")],steps=3000))
    start=time.monotonic()
    for j in range(1,3001):
        x,y,q,target=random_episode(20)
        logits=m(x,y,q)
        loss=F.softplus(-logits*target).mean()
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(),1.)
        opt.step()
        sched.step()
        if j in (500,1500,3000):
            buf=io.BytesIO()
            torch.save(m.state_dict(),buf)
            f=P/f"{j}.pt"
            atomic(f,buf.getvalue())
            seal(D/f"{j}.json",dict(sha=sha(f)))
            print(j,round(time.monotonic()-start,1),loss.item(),flush=True)
