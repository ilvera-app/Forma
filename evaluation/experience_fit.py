from discovery.experience import Experience,practice,evolve,F,torch
from forma.paths import *
import io,time
P=STATE/"experience"
D=HOME/"results/experience"
def model(step=2400):
    m=Experience()
    f=P/f"{step}.pt"
    require(sha(f)==read(D/f"{step}.json")["sha"],"changed experience")
    m.load_state_dict(torch.load(f,map_location="cpu",weights_only=True)["net"])
    return m.eval()
def train():
    torch.set_num_threads(2)
    torch.manual_seed(347894)
    m=Experience()
    opt=torch.optim.AdamW(m.parameters(),lr=.006)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,2400,eta_min=.0003)
    seal(D/"train.json",dict(files=[sha(__file__),sha(HOME/"discovery/experience.py")],seed=347894,steps=2400,batch=12))
    start=time.perf_counter()
    for j in range(2401):
        if j in (0,200,800,1600,2400):
            buf=io.BytesIO()
            torch.save(dict(net=m.state_dict(),opt=opt.state_dict(),schedule=sched.state_dict(),rng=torch.get_rng_state()),buf)
            f=P/f"{j}.pt"
            atomic(f,buf.getvalue())
            seal(D/f"{j}.json",dict(sha=sha(f),worlds=j*12))
            print(j,round(time.perf_counter()-start,1),float(m.init.detach()),flush=True)
            data=torch.load(f,map_location="cpu",weights_only=True)
            m.load_state_dict(data["net"])
            opt.load_state_dict(data["opt"])
            sched.load_state_dict(data["schedule"])
            torch.set_rng_state(data["rng"])
        if j==2400:break
        epi,(x,a,y)=practice(12,j%3!=0)
        w=m.adapt(epi)
        pred=evolve(w,x,a)
        loss=F.softplus(-2*pred*y).mean()
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(),1.)
        opt.step()
        sched.step()
if __name__=="__main__":train()
