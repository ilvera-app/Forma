from discovery.coupled_field import Coupled,examples,torch
from forma.paths import *
import io,time
R=HOME/"results/intent-field/coupled"
P=STATE/"intent-field/coupled"
if __name__=="__main__":
    torch.set_num_threads(3)
    torch.manual_seed(64821)
    m=Coupled()
    seal(R/"training.json",dict(files=[sha(__file__),sha(HOME/"discovery/coupled_field.py")],steps=2400))
    opt=torch.optim.AdamW(m.parameters(),lr=.004)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,2400,eta_min=.0004)
    start=time.monotonic()
    for j in range(2401):
        if j in (0,400,1200,2400):
            buf=io.BytesIO()
            torch.save(m.state_dict(),buf)
            f=P/f"{j}.pt"
            atomic(f,buf.getvalue())
            seal(R/f"{j}.json",dict(sha=sha(f)))
            if j:print(j,time.monotonic()-start,loss.item(),float((v*y>0).float().mean()),flush=True)
        if j==2400:break
        x,z,q,y=examples(24,[32,48,64][j%3],[8,10,12][j//3%3])
        v=m.predict(x,z,z,q)
        loss=torch.nn.functional.softplus(-v*y).mean()
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(),1.)
        opt.step()
        sched.step()
