from discovery.associative import Associations,experiences,torch,F
from forma.paths import *
import io,time
P=STATE/"experience/encoder"
D=HOME/"results/experience/encoder"
def restore(j=2600):
    m=Associations()
    file=P/f"{j}.pt"
    require(sha(file)==read(D/f"{j}.json")["sha"],"checkpoint")
    m.load_state_dict(torch.load(file,map_location="cpu",weights_only=True)["net"])
    return m.eval()
if __name__=="__main__":
    torch.manual_seed(371)
    torch.set_num_threads(2)
    m=Associations()
    opt=torch.optim.AdamW(m.parameters(),lr=.004)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,2600,eta_min=.0004)
    seal(D/"train.json",dict(files=[sha(__file__),sha(HOME/"discovery/associative.py")],steps=2600,batch=16))
    start=time.monotonic()
    for j in range(2601):
        if j in [0,500,1300,2600]:
            buf=io.BytesIO()
            torch.save(dict(net=m.state_dict(),opt=opt.state_dict(),rng=torch.get_rng_state(),schedule=sched.state_dict()),buf)
            f=P/f"{j}.pt"
            atomic(f,buf.getvalue())
            seal(D/f"{j}.json",dict(sha=sha(f),worlds=j*16))
            print(j,round(time.monotonic()-start,1),flush=True)
        if j==2600:break
        x,y,q,target=experiences(16)
        logits=m(x,y,q)
        loss=F.softplus(-logits*target).mean()
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(m.parameters(),1.)
        opt.step()
        sched.step()
