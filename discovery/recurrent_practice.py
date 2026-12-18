"""A bounded feedback loop. Choose experiments, observe hidden effects, revise, audit."""
from .recurrent_map import Dynamics,Extractor,torch,np
from .relation_learn import practice
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import time,io,secrets,copy,sys
import torch.nn.functional as F

P=STATE/"recurrent-v1"
D=HOME/"results/recurrent-v1"
ROUNDS=4
PER=768
GATE=256

def generate(seed):
    rng=np.random.default_rng(seed)
    mode=rng.integers(10)
    if mode<3:return practice(seed)
    x=rng.choice([-1.,1.],size=(48,12))
    s=np.tile(rng.choice([-1.,1.],size=8),(len(x),1))
    if mode<6:
        # Random state machines with a persistent transition law. A symbol
        # can route, invert, combine, overwrite or preserve any state channel.
        width=int(rng.choice([2,3,4]))
        m=2**width
        first=rng.integers(0,8+width,(m,8))
        second=rng.integers(0,8+width,(m,8))
        mix=rng.random((m,8))<rng.uniform(0,.35)
        flip=np.where(rng.random((m,8))<.08,-1,1)
        for word in np.split(x,12//width,axis=1):
            idx=(word>0)@(1<<np.arange(width))
            avail=np.c_[s,word]
            a=np.take_along_axis(avail,first[idx],1)
            b=np.take_along_axis(avail,second[idx],1)
            s=np.where(mix[idx],a*b,a)*flip[idx]
    elif mode<8:
        # Unknown length and time order of independent rearrangements.
        s=x[:,:8].copy()
        for j in rng.permutation(4)[:rng.integers(2,5)]:
            s=np.where(x[:,[8+j]]>0,s[:,rng.permutation(8)],s)
        if rng.random()<.5:
            flag=x[:,[rng.integers(8,12)]]>0
            for _ in range(rng.integers(1,6)):
                i,j=rng.choice(8,2,replace=False)
                s[:,[i,j]]=np.where(flag,np.sort(s[:,[i,j]],axis=1),s[:,[i,j]])
    else:
        s=x[:,:8].copy()
        for t in range(int(rng.integers(2,13))):
            i,j,k=rng.choice(8,3,replace=False)
            lhs=s[:,j] if rng.random()<.65 else x[:,rng.integers(12)]
            rhs=s[:,k]
            s[:,i]=[np.minimum(lhs,rhs),np.maximum(lhs,rhs),lhs*rhs,np.where(lhs>0,rhs,s[:,i])][rng.integers(4)]
    return x[:,rng.permutation(12)],s[:,rng.permutation(8)]

def setup():
    global extractor
    torch.set_num_threads(1)
    extractor=Extractor()
def produce(seeds):
    x,y=map(np.stack,zip(*(generate(s)for s in seeds)))
    f,e=extractor.build(x[:,:32],y[:,:32],x[:,32:])
    # The trainer can ask for eight of sixteen outcomes per situation.
    return f.numpy(),e.numpy(),y[:,32:].astype(np.float32)
def design():
    hashes={n:sha(HOME/"discovery"/(n+".py"))for n in
         ["recurrent_practice","order_search","recurrent_map","relation_bank","relation_model","relation_learn"]}
    path=D/"design.json"
    if not path.exists():
        seal(path,dict(files=hashes,seed=secrets.randbits(46),rounds=ROUNDS,train=PER,gate=GATE,
            criterion="Promotion requires improvement in mean effect log loss on new worlds and no lower exact effect count. No reuse of gate worlds for training."))
    p=read(path)
    require(p["files"]==hashes,"changed")
    return p

def checkpoint(m,arm,j):
    buf=io.BytesIO()
    torch.save(m.state_dict(),buf)
    path=P/f"{arm}-{j}.pt"
    require(not path.exists() or path.read_bytes()==buf.getvalue(),"checkpoint collision")
    if not path.exists():atomic(path,buf.getvalue())
    return sha(path)

@torch.no_grad()
def measure(m,batch):
    f,e,y=batch
    out=m(f,e)[-1]
    return dict(loss=float(F.softplus(-out*y).mean()),exact=int((y*out>0).all(-1).sum()),
                bit=float((y*out>0).float().mean()),n=y.shape[0]*y.shape[1])
@torch.no_grad()
def choose(m,f,e,arm,rand):
    if arm=="random":return rand.argsort(1)[:,:8]
    logits=m(f,e)
    uncertainty=1-torch.tanh(logits[-1]/2).abs().mean(-1)
    change=(logits[-1].sigmoid()-f[...,0].sigmoid()).abs().mean(-1)
    score=uncertainty+change+.12*rand
    selected=score.topk(4,1).indices
    more=rand.clone()
    more.scatter_(1,selected,-1)
    return torch.cat([selected,more.topk(4,1).indices],1)
def train():
    spec=design()
    start=time.perf_counter()
    torch.set_num_threads(3)
    torch.manual_seed(1326)
    initial=Dynamics()
    agents={arm:copy.deepcopy(initial)for arm in ["active","random","reset"]}
    history={a:[]for a in agents}
    audit=[]
    with ProcessPoolExecutor(5,initializer=setup)as pool:
        for j in range(1,ROUNDS+1):
            startseed=spec["seed"]+(j-1)*(PER+GATE)
            seeds=list(range(startseed,startseed+PER+GATE))
            chunks=list(pool.map(produce,[seeds[i:i+16]for i in range(0,len(seeds),16)]))
            batch=[torch.tensor(np.concatenate(v),dtype=torch.float32)for v in zip(*chunks)]
            f,e,y=[v[:PER]for v in batch]
            held=[v[PER:]for v in batch]
            rand=torch.rand((len(f),f.shape[1]))
            record=dict(round=j,baseline=measure(initial,held))
            for arm,current in agents.items():
                torch.manual_seed(942+j)
                selected=choose(current,f,e,arm,rand)
                examples=[v[torch.arange(PER)[:,None],selected]for v in [f,e,y]]
                if arm=="reset":history[arm]=[]
                history[arm].append(examples)
                # Rehearse a bounded subset of earlier observed experiences.
                bank=[torch.cat(items)for items in zip(*history[arm])]
                student=copy.deepcopy(initial if arm=="reset"else current)
                opt=torch.optim.AdamW(student.parameters(),lr=.004)
                for _ in range(6):
                    for step in range(16):
                        ids=torch.randint(0,len(bank[0]),(48,))
                        a,b,target=[v[ids]for v in bank]
                        scores=student(a,b)
                        loss=F.softplus(-scores*target).mean()
                        opt.zero_grad()
                        loss.backward()
                        torch.nn.utils.clip_grad_norm_(student.parameters(),2)
                        opt.step()
                before=measure(current,held)
                after=measure(student,held)
                accept=after["loss"]<before["loss"]and after["exact"]>=before["exact"]
                if accept or arm=="reset":agents[arm]=student
                record[arm]=dict(before=before,after=after,accepted=accept,
                    sha=checkpoint(agents[arm],arm,j),student=checkpoint(student,arm+"-candidate",j),
                    query_hash=key(selected.tolist()))
                print(j,arm,round(before["loss"],4),round(after["loss"],4),after["exact"],accept,flush=True)
            audit.append(record)
            seal(D/f"round-{j}.json",record)
    seal(D/"training.json",dict(pin=sha(D/"design.json"),audit=audit,seconds=time.perf_counter()-start))
if __name__=="__main__":train()
