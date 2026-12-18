from discovery.latent_judge import torch,Judge,F,random_targets
from forma.paths import *
import io,time
D=HOME/"results/coordinate-v1"
P=STATE/"coordinate-v1"

def load(step):
    f=P/f"judge-{step}.pt"
    require(sha(f)==read(D/f"judge-{step}.json")["sha"],"judge")
    m=Judge()
    m.load_state_dict(torch.load(f,map_location="cpu",weights_only=True)["net"])
    return m.eval()
def fit():
    torch.set_num_threads(2)
    torch.manual_seed(83474)
    m=Judge()
    n=3200
    b=64
    opt=torch.optim.AdamW(m.parameters(),lr=.004)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,n,eta_min=.0004)
    seal(D/"judge-plan.json",dict(files=[sha(__file__),sha(HOME/"discovery/latent_judge.py")],
            total=n,batch=b,seed=83474,goal="General sparse random functions, use final checkpoint."))
    start=time.monotonic()
    value=0.
    for j in range(n+1):
        if j in (0,400,1200,n):
            buf=io.BytesIO()
            torch.save(dict(net=m.state_dict(),opt=opt.state_dict(),schedule=sched.state_dict(),rng=torch.get_rng_state()),buf)
            f=P/f"judge-{j}.pt"
            atomic(f,buf.getvalue())
            seal(D/f"judge-{j}.json",dict(sha=sha(f),functions=j*b))
            print(j,round(value/max(1,j),4),round(time.monotonic()-start,1),flush=True)
        if j==n:break
        x=torch.randint(2,(b,48,8))*2.-1
        z=torch.randn(b,48,5)@torch.randn(b,5,8)
        x=torch.where(torch.rand(b,1,1)<.25,z.sign(),x)
        y=random_targets(x,1).squeeze(2)
        pred=m(x[:,:32],y[:,:32],x[:,32:])
        loss=F.softplus(-pred*y[:,32:]).mean()
        value+=float(loss.detach())
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(),1.)
        opt.step()
        sched.step()
if __name__=="__main__":fit()
