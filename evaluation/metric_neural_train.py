from discovery.intent_field import Field,practice,torch,F
from forma.paths import *
from discovery.intent_metric import Metric
import io,time
P=STATE/"intent-field/metric"
D=HOME/"results/intent-field/metric"
def train():
    torch.set_num_threads(3)
    torch.manual_seed(245711)
    model=Metric()
    seal(D/"train.json",dict(files=[sha(__file__),sha(HOME/"discovery/intent_metric.py"),sha(HOME/"discovery/intent_field.py")],steps=3000,params=sum(v.numel()for v in model.parameters())))
    opt=torch.optim.AdamW(model.parameters(),lr=.002)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,3000,eta_min=.00018)
    start=time.monotonic()
    for j in range(5201):
        if j in (0,400,1400,2200,3000):
            buf=io.BytesIO()
            torch.save(model.state_dict(),buf)
            f=P/f"{j}.pt"
            atomic(f,buf.getvalue())
            seal(D/f"{j}.json",dict(sha=sha(f),step=j))
            print(j,round(time.monotonic()-start,1),flush=True)
        if j==3000:break
        x,o,f,q,y=practice(96,[24,32,40][j%3],[6,9,12][j//3%3])
        v=model(x,o,f,q)
        loss=F.softplus(-v*y).mean()
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.)
        opt.step()
        sched.step()
        if j%500==499:print(j,loss.item(),(v*y>0).float().mean().item(),flush=True)
if __name__=="__main__":train()
