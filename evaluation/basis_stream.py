"""Independent practice. No owner imports and no families or checkpoints chosen by test results."""
import time,sys
from discovery.online_basis import BasisStream,torch
from discovery.emergent_field import random_circuits
from discovery.coordinate_practice import draw
from forma.paths import *

D=HOME/"results/basis-stream"
P=STATE/"basis-stream"
STEPS=1600
BATCH=12
MARKS=(0,160,320,640,960,1280,1600)
SEED=195119

def random_process(b,d,c):
    x=torch.randint(2,(b,40,d))*2.-1
    hidden=x
    def source(t):
        return t.gather(2,torch.randint(t.size(2),(b,1,c)).expand(-1,40,-1))
    for j in range(3):
        a,bits,s=source(hidden),source(hidden),source(hidden)
        w=torch.randn(len(x),1,c,5)
        v=(torch.stack([a,bits,s,a*bits,a*s],-1)*w).sum(-1)
        hidden=torch.cat([hidden,torch.where(v>0,1.,-1.)],-1)
    z=source(hidden)
    return x,z

def incoming(i):
    # Fresh parameterizations at each step. No unseen benchmark mechanisms in this source.
    j=i%10
    if j in (0,1,2,3):
        x,z,q,y=random_circuits(BATCH,i%3)
    elif j in (4,5,6):
        x,z,q,y=draw(("logical","mix","register")[j-4],BATCH)
    else:
        d,c=((10,5),(12,8),(14,6))[j-7]
        return random_process(BATCH,d,c)
    return torch.cat([x,q],1),torch.cat([z,y],1)

def train(arm):
    require(arm in ("grow","fixed","parallel","single"),"arm")
    torch.set_num_threads(2)
    torch.manual_seed(SEED)
    depth=1 if arm=="grow" else read(D/"grow/log.json")[-1]["depth"]
    m=BasisStream(max_depth=5,initial=depth if arm=="fixed"else 1,
                  grow=arm in ("grow","parallel"),reuse=arm!="parallel")
    # For the raw-input control equalize the times at which the additional modules appear.
    births=[] if arm!="parallel" else read(D/"grow/log.json")[-1]["births"]
    files=[sha(v) for v in (__file__,HOME/"discovery/growing_basis.py",HOME/"discovery/online_basis.py",
         HOME/"discovery/emergent_field.py",HOME/"discovery/coordinate_practice.py")]
    seal(D/arm/"protocol.json",dict(files=files,arm=arm,steps=STEPS,batch=BATCH,seed=SEED,settings=m.settings,
         schedule=births,goal="Compare final states using identical chronological data. No test tuning."))
    log=[]
    start=time.monotonic()
    digest=hashlib.sha256()
    for i in range(STEPS+1):
        if i in MARKS:
            path=P/arm/f"{i}.pt"
            m.save(path)
            m=BasisStream.load(path)
            info=dict(step=i,depth=len(m.net.layers),worlds=m.worlds,sha=sha(path),
                births=list(m.born),loss=list(m.history),data=digest.hexdigest(),
                parameters=sum(t.numel()for t in m.net.parameters()))
            if arm!="grow":
                require(info["data"]==read(D/"grow"/f"{i}.json")["data"],"practice drift")
            log.append(info)
            seal(D/arm/f"{i}.json",info)
            print(arm,i,info["depth"],info["loss"][-2:],round(time.monotonic()-start,1),flush=True)
        if i==STEPS:break
        x,z=incoming(i)
        for t in (x,z):digest.update(t.numpy().tobytes())
        if arm=="parallel":
            m.settings["max_depth"]=len(m.net.layers)
        m.update(x,z)
        if arm=="parallel":
            m.settings["max_depth"]=5
            if m.step in births:m._expand()
    seal(D/arm/"log.json",log)

def load(arm,step=STEPS):
    f=P/arm/f"{step}.pt"
    require(sha(f)==read(D/arm/f"{step}.json")["sha"],"checkpoint")
    return BasisStream.load(f)
if __name__=="__main__":train(sys.argv[1])
