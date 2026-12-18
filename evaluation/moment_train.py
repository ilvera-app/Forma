from discovery.intent_field import Field,practice,torch,F
from forma.paths import *
from discovery.moment_mind import Moments as Metric,varied
import io,time
P=STATE/"intent-field/moments"
D=HOME/"results/intent-field/moments"
def train():
    torch.set_num_threads(3)
    torch.manual_seed(245711)
    model=Metric()
    seal(D/"train.json",dict(files=[sha(__file__),sha(HOME/"discovery/moment_mind.py"),sha(HOME/"discovery/intent_field.py")],steps=1800,params=sum(v.numel()for v in model.parameters())))
    opt=torch.optim.AdamW(model.parameters(),lr=.002)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,1800,eta_min=.00018)
    start=time.monotonic()
    for j in range(1801):
        if j in (0,400,900,1400,1800):
            buf=io.BytesIO()
            torch.save(model.state_dict(),buf)
            f=P/f"{j}.pt"
            atomic(f,buf.getvalue())
            seal(D/f"{j}.json",dict(sha=sha(f),step=j))
            print(j,round(time.monotonic()-start,1),flush=True)
        if j==1800:break
        x,o,f,q,y=varied(48,[24,32,40][j%3],[6,9,12][j//3%3])
        v=model(x,o,f,q)
        loss=F.softplus(-v*y).mean()
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
        opt.step()
        sched.step()
        if j%500==499:print(j,loss.item(),(v*y>0).float().mean().item(),flush=True)
if __name__=="__main__":train()
