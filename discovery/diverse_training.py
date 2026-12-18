"""Independent practice tasks. No import of test owners, cases or answer keys."""
from .inductive_model import Inductive,Evidence,np,torch
from .recurrent_practice import generate
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import torch.nn.functional as F
import io,time,secrets,sys,copy

P=STATE/"induction-v1"
D=HOME/"results/induction-v1"
KINDS=["replay","sparse","routing","equations","circuit","coupled","stream","projection","noisy","polynomial"]
def practice(kind,seed):
    rng=np.random.default_rng(seed)
    n=48
    x=rng.choice([-1.,1.],size=(n,12))
    if kind=="replay":
        x,y=generate(seed)
    elif kind in ("equations","polynomial"):
        # Partially occupied binary words. Never use an equal six/six pair.
        a,b=rng.integers(1,6,2)
        c=rng.integers(0,13-a-b)
        u,v,w=[(s>0)@(1<<np.arange(s.shape[1]))+rng.integers(-23,23)
             for s in (x[:,:a],x[:,a:a+b],x[:,a+b:a+b+c])]
        if kind=="equations":
            value=u*v+w
        else:
            value=rng.integers(1,9)*u+v*w-w*w
        y=((value[:,None]>>np.arange(8))&1)*2.-1
    elif kind in ("routing","projection"):
        y=x[:,:8].copy()
        for index in rng.permutation(4)[:rng.integers(1,5)]:
            y=np.where(x[:,[8+index]]>0,y[:,rng.permutation(8)],y)
        if kind=="projection":
            ids=rng.choice(8,rng.integers(2,7),replace=False)
            choose=x[:,rng.integers(8,12)]>0
            sub=y[choose][:,ids]
            labels=rng.permutation(len(ids)+1)
            for total in range(len(ids)+1):
                cell=(sub>0).sum(1)==total
                out=np.full(len(ids),-1.)
                out[rng.choice(len(ids),total,replace=False)]=1
                sub[cell]=out
            y[np.ix_(choose,ids)]=sub
    elif kind=="sparse":
        cols=[]
        for _ in range(8):
            k=rng.integers(1,6)
            ids=rng.choice(12,k,replace=False)
            cols.append(rng.choice([-1.,1.],size=2**k)[(x[:,ids]>0)@(1<<np.arange(k))])
        y=np.stack(cols,1)
    elif kind in ("circuit","coupled"):
        # Directed random Boolean programs with shared contextual changes.
        y=np.empty((n,8))
        k=rng.integers(1,5)
        ids=rng.choice(12,k,replace=False)
        idx=(x[:,ids]>0)@(1<<np.arange(k))
        shared=rng.integers(12)
        for j in range(8):
            src=np.column_stack([x,y[:,:j]])
            a,b=rng.choice(src.shape[1],2,replace=False)
            if j and rng.random()<.75:b=rng.integers(12,12+j)
            table=rng.choice([-1.,1.],4)
            y[:,j]=table[(src[:,a]>0)*2+(src[:,b]>0)]
            if kind=="coupled" or rng.random()<.3:
                flag=idx==rng.integers(2**k)
                y[flag,j]=x[flag,shared]
    elif kind=="stream":
        h=rng.integers(3,14)
        state=np.tile(rng.choice([-1.,1.],h),(n,1))
        width=rng.choice([1,2,3])
        parent=rng.integers(h+width,size=(1<<width,h))
        sign=rng.choice([-1.,1.],size=parent.shape,p=[.15,.85])
        for token in np.split(x,12//width,axis=1):
            t=(token>0)@(1<<np.arange(width))
            state=np.take_along_axis(np.column_stack([state,token]),parent[t],1)*sign[t]
        y=state[:,rng.integers(h,size=8)]
    else:
        y=np.where(x@rng.normal(size=(12,8))+rng.normal(size=(n,8))>0,1.,-1.)
    x=x[:,rng.permutation(12)]
    y=y[:,rng.permutation(8)]
    for _ in range(16):
        r=[]
        for j in range(2):
            k=int(rng.integers(1,6))
            v=y[:,rng.choice(8,k,replace=False)]
            if rng.random()<.5:
                r.append(np.where(v@rng.normal(size=k)>0,1.,-1.))
            else:
                r.append(rng.choice([-1.,1.],2**k)[(v>0)@(1<<np.arange(k))])
        rewards=np.stack(r,axis=1)
        if (rewards[:32]>0).all(1).sum()>=2 and np.all(abs(rewards[:32].mean(0))<.95):break
    return x,y,rewards

def setup():
    global agent
    torch.set_num_threads(1)
    agent=Evidence()
def packet(job):
    family,seed=job
    x,y,r=map(np.stack,zip(*(practice(family,seed+i)for i in range(8))))
    # Labels of 16 unfamiliar actions are used only by the training objective.
    signals=agent.build(x[:,:32],y[:,:32],r[:,:32],x[:,32:])
    target=(y[:,32:]>0)@(1<<np.arange(7,-1,-1))
    ok=(r[:,32:]>0).all(2)
    return [v.numpy().astype(np.float16)for v in signals]+[target,ok]

def design():
    hashes={n:sha(HOME/"discovery"/(n+".py"))for n in ["diverse_training","latent_factors","conditional_laws","recode","inductive_model","recurrent_practice","order_search","relation_bank","relation_model","relation_learn"]}
    f=D/"protocol.json"
    if not f.exists():
        seal(f,dict(files=hashes,seed=secrets.randbits(50),rounds=4,per_kind=80,gate_per_kind=16,
            kinds=KINDS,base=sha(STATE/"neural_core/joint-2200.pt"),criterion="Use decision log loss across new validation worlds. No decrease in total successful choices or increase in choice loss. Keep rejected weights out."))
    p=read(f)
    require(p["files"]==hashes and p["base"]==sha(STATE/"neural_core/joint-2200.pt"),"changed")
    return p
def snapshot(model,tag):
    b=io.BytesIO()
    torch.save(model.state_dict(),b)
    f=P/(tag+".pt")
    require(not f.exists()or f.read_bytes()==b.getvalue(),"checkpoint collision")
    if not f.exists():atomic(f,b.getvalue())
    return sha(f)
def losses(m,rows):
    *features,ids,ok=rows
    rank,state,_=m(*features)
    state_loss=F.cross_entropy(state.flatten(0,1),ids.flatten())
    decision=F.binary_cross_entropy_with_logits(rank,ok)
    # All positive actions share credit. Some practice cases have none.
    relative=(-(rank.log_softmax(1)*ok).sum(1)/ok.sum(1).clamp_min(1)).mean()
    return state_loss,decision,relative,rank
@torch.no_grad()
def measure(m,rows):
    a,b,c,score=losses(m,rows)
    return dict(state=float(a),decision=float(b),rank=float(c),success=int(rows[-1].gather(1,score.argmax(1,keepdim=True)).sum()))
def update(model,bank,arm,step):
    torch.manual_seed(416+step)
    student=copy.deepcopy(model)
    optimizer=torch.optim.AdamW(student.parameters(),lr=.004)
    for _ in range(220):
        index=torch.randint(0,len(bank[0]),(32,))
        a,b,c,_=losses(student,[v[index]for v in bank])
        loss=a if arm=="state" else .45*a+b+.6*c
        optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(student.parameters(),2)
        optimizer.step()
    return student

def train():
    start=time.perf_counter()
    torch.manual_seed(416)
    torch.set_num_threads(3)
    spec=design()
    init=Inductive()
    models={k:copy.deepcopy(init)for k in ["decision","state","narrow"]}
    log=[]
    banks={k:[]for k in ["wide","narrow"]}
    with ProcessPoolExecutor(5,initializer=setup)as pool:
        for j in range(1,5):
            for source in ("wide","narrow"):
                jobs=[(kind if source=="wide"else "replay",spec["seed"]+100000*j+i*8+idx*1000+(0 if source=="wide"else 20000))
                      for i in range(12 if source=="wide"else 10) for idx,kind in enumerate(KINDS)]
                cached=P/(source+str(j)+".npz")
                if not cached.exists():
                    chunks=list(pool.map(packet,jobs,chunksize=2))
                    buf=io.BytesIO()
                    np.savez(buf,*[np.concatenate(v)for v in zip(*chunks)])
                    atomic(cached,buf.getvalue())
                with np.load(cached)as saved:rows=[torch.from_numpy(a).float()for a in saved.values()]
                rows[-2]=rows[-2].long()
                if source=="wide":held=[v[800:]for v in rows]
                banks[source].append([v[:800].clone()for v in rows])
            result=dict(round=j,initial=measure(init,held))
            for arm,m in models.items():
                source="narrow" if arm=="narrow"else "wide"
                data=[torch.cat(v)for v in zip(*banks[source])]
                before=measure(m,held)
                student=update(m,data,arm,j)
                after=measure(student,held)
                accept=after["decision"]<before["decision"]and after["success"]>=before["success"]
                if accept or arm!="decision":models[arm]=student
                result[arm]=dict(before=before,after=after,gate=accept,sha=snapshot(models[arm],f"{arm}-{j}"))
                print(j,arm,round(before["decision"],4),round(after["decision"],4),before["success"],after["success"],accept,flush=True)
            seal(D/f"round-{j}.json",result)
            log.append(result)
    seal(D/"training.json",dict(pin=sha(D/"protocol.json"),seconds=time.perf_counter()-start,log=log))
if __name__=="__main__":train()
