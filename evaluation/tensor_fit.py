"""Independent online neural training on observed effects of small random circuits."""
from discovery.tensor_process import TensorProcess,torch,F
from forma.paths import *
import io,time,copy
D=HOME/"results/continuity-v2/tensor"
P=STATE/"continuity-v2/tensor"

def draw(n,d=9,c=7,b=12):
    x=torch.randint(2,(b,n+8,d))*2.-1
    def pick():return x.gather(2,torch.randint(d,(b,1,c)).expand(b,n+8,c))
    # Vary arity, polarity, and add independently triggered switches.
    y=pick()
    for _ in range(2):
        y=torch.where(torch.rand(b,1,c)<.55,y*pick(),y)
    mixed=torch.where(pick()>0,y,pick())
    y=torch.where(torch.rand(b,1,c)<.1,mixed,y)
    y=y*(torch.randint(2,(b,1,c))*2.-1)
    return x[:,:n],y[:,:n],x[:,n:],y[:,n:]

def fit():
    torch.set_num_threads(2)
    torch.manual_seed(201421)
    net=TensorProcess()
    opt=torch.optim.AdamW(net.parameters(),lr=.009)
    seal(D/"protocol.json",dict(files=[sha(__file__),sha(HOME/"discovery/tensor_process.py")],
        seed=201421,stages=8,batches=80,practice_widths=[7,8,9],goal="Last admitted. No exact losses on fixed guard and lower log loss. No test gradients."))
    guard=[draw(32,d=d,b=8) for d in (7,8,9)]
    @torch.no_grad()
    def measure():
        v=torch.cat([net(x,y,q)*z for x,y,q,z in guard])
        return (v>0).all(-1),float(F.softplus(-v).mean())
    def save_state(step):
        f=P/f"{step}.pt"
        buf=io.BytesIO()
        torch.save(dict(net=net.state_dict(),opt=opt.state_dict(),step=step,guard=guard,rng=torch.get_rng_state()),buf)
        atomic(f,buf.getvalue())
        return sha(f)
    seal(D/"0.json",dict(sha=save_state(0)))
    log=[]
    start=time.monotonic()
    for step in range(1,9):
        old,before=measure()
        prior=copy.deepcopy(net.state_dict()),copy.deepcopy(opt.state_dict())
        for i in range(80):
            x,y,q,z=draw((16,24,32,40)[i%4],d=7+(step+i)%3)
            loss=F.softplus(-net(x,y,q)*z).mean()
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(net.parameters(),1.)
            opt.step()
        new,after=measure()
        lost=int((old&~new).sum())
        accept=not lost and after<before
        if not accept:
            net.load_state_dict(prior[0])
            opt.load_state_dict(prior[1])
        entry=dict(sha=save_state(step),worlds=step*960,accepted=accept,lost=lost,
                 pre=int(old.sum()),proposed=int(new.sum()),old=before,new=after)
        log.append(entry)
        seal(D/f"{step}.json",entry)
        print(step,accept,lost,int(old.sum()),int(new.sum()),round(time.monotonic()-start,1),flush=True)
    seal(D/"log.json",log)

def load(step):
    f=P/f"{step}.pt"
    require(sha(f)==read(D/f"{step}.json")["sha"],"training")
    m=TensorProcess()
    m.load_state_dict(torch.load(f,weights_only=True,map_location="cpu")["net"])
    return m.eval()
if __name__=="__main__":fit()
