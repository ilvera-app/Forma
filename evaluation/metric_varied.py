"""Different sensor populations. No tasks, operator labels, or test data enter practice."""
from discovery.relation_kernel import MetricStream
from forma.paths import *
import torch,time

P=STATE/"basis-stream/varied"
D=HOME/"results/basis-stream/varied"
SEED=818185
def observe(step,b=12,n=40,d=12,c=8):
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(SEED+step)
        r=int(torch.randint(4,d+1,()))
        x=torch.randint(2,(b,n,r))*2.-1
        # A varying number of noisy cameras can observe the same latent channel.
        if r<d:
            w=torch.randn(b,r,d-r)
            axis=torch.rand(b,d-r).argsort(1)%r
            direct=x.gather(2,axis[:,None].expand(-1,n,-1))
            signal=direct+torch.rand(b,1,d-r).square()*(x@w)
            x=torch.cat([x,torch.where(signal>0,1.,-1.)],-1)
        state=x[:,:,:r]
        for j in range(int(torch.randint(1,4,()))):
            width=int(torch.randint(1,6,()))
            cols=torch.rand(b,c,state.size(-1)).argsort(-1)[:,:,:width]
            v=state.gather(2,cols.flatten(1)[:,None].expand(-1,n,-1)).view(b,n,c,-1)
            key=(v>0).long()@(1<<torch.arange(v.size(-1)))
            table=torch.randint(2,(b,c,1<<v.size(-1)))*2.-1
            z=table.gather(2,key.mT).mT
            state=torch.cat([state,z],2)
        return x.gather(2,torch.rand(b,d).argsort(1)[:,None].expand(-1,n,-1)),z

def train():
    torch.set_num_threads(2)
    m=MetricStream()
    files=[sha(q) for q in (__file__,HOME/"discovery/relation_kernel.py",HOME/"discovery/adaptive_basis.py",
             HOME/"discovery/online_basis.py")]
    require(not (P/"stage-0.pt").exists(),"preserve snapshots")
    seal(D/"protocol.json",dict(files=files,settings=m.settings,steps=960,seed=SEED,
        goal="Vary redundant and mixed sensors with random rules. Compare endpoint on a new set of matched worlds and shifted mechanisms. No special parity generator in training."))
    log=[]
    start=time.monotonic()
    for stage in range(8):
        for j in range(120):
            x,z=observe(stage*120+j)
            m.update(x,z)
        file=P/f"stage-{stage}.pt"
        m.save(file)
        m=MetricStream.load(file)
        row=dict(sha=sha(file),updates=m.step,worlds=m.worlds,depth=len(m.net.layers),born=m.born.copy(),
                 recent_loss=m.history[-1])
        log.append(row)
        seal(D/f"stage-{stage}.json",row)
        print(stage,m.worlds,m.step,row["depth"],round(row["recent_loss"],4),round(time.monotonic()-start,1),flush=True)
    seal(D/"log.json",log)
if __name__=="__main__":train()
