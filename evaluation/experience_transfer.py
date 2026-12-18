"""Independent task transfer with only initial state, actions and final outcomes."""
from evaluation.experience_fit import *
from evaluation.terminal_owner import WORLDS,draw
from discovery.latent_transition import Lifted
from evaluation.terminal_fit import tensors
import secrets,sys,numpy as np
def plan():
    f=D/"protocol.json"
    files=[sha(q)for q in [__file__,HOME/"evaluation/terminal_owner.py",HOME/"evaluation/coupled_owner.py",D/"train.json",
        HOME/"discovery/latent_transition.py",HOME/"discovery/experience.py"]]
    if not f.exists():
        seal(f,dict(files=files,systems=[[name,secrets.randbits(51)+(1<<60)]for name in WORLDS for _ in range(4)],
           sizes=[32,128,512],durations=[3,4,5,6],horizons=[1,12],queries=128,
           primary="Fixed 8 updates from final shared checkpoint vs initial, 8 and 800 scratch Adam steps at 32 episodes. 12-step exact, no family or seed input."))
    p=read(f)
    require(p["files"]==files,"versions")
    return p
def trainset(p):
    data=[]
    for t in p["durations"]:
        raw=tensors([(*x,y)for k,i in p["systems"]for x,y in [draw(k,i,i+t,max(p["sizes"])//4,t)]])
        data.append(raw)
    return data
def samples(p,t):
    for k,i in p["systems"]:
        yield draw(k,i,i+5528+t,p["queries"],t,True)
def scratch(episodes,save):
    # Reuse the sparse initialization and regularization from the previous data-size test.
    torch.manual_seed(13917)
    m=Lifted(episodes[0][0].size(0),6,4)
    with torch.no_grad():
        m.mix.w.mul_(.22)
        m.out.w.mul_(.15)
    opt=torch.optim.AdamW(m.parameters(),lr=.014)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,800,eta_min=.001)
    for j in range(800):
        x,a,y=episodes[j%len(episodes)]
        ids=torch.randint(x.shape[1],(48,))
        loss=F.softplus(-m(x[:,ids],a[:,ids])*y[:,ids]).mean((1,2)).sum()
        loss=loss+m.mix.w.abs().sum()*.0025+m.out.w.abs().sum()*.003+m.bias.w.square().sum()*.0005
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
        if j+1 in [8,800]:save(f"scratch{j+1}",m)
def run(p,stage):
    torch.set_num_threads(2)
    raw=trainset(p)
    tests={str(t):tensors([q for q,_ in samples(p,t)])for t in p["horizons"]}
    output={}
    for n in p["sizes"]:
        episodes=[tuple(v[:,:n//4]for v in group)for group in raw]
        rows={}
        @torch.no_grad()
        def save(tag,fn):
            rows[tag]={t:((fn(x,a)>0).long()@(1<<torch.arange(6))).tolist()for t,(x,a)in tests.items()}
        if stage=="scratch":
            scratch(episodes,save)
        elif stage=="shared":
            with torch.no_grad():
                for j in (0,200,800,1600,2400):
                    w=model(j).adapt(episodes)
                    require(torch.isfinite(w).all(),"nonfinite learner")
                    save(f"meta{j}",lambda x,a:evolve(w,x,a))
                perm=[(x,a,y.roll(1,1))for x,a,y in episodes]
                w=model().adapt(perm)
                save("shuffle",lambda x,a:evolve(w,x,a))
        else:raise ValueError(stage)
        output[n]=rows
        print(n,stage,flush=True)
    seal(D/f"{stage}.json",dict(version=key(p),answers=seal(P/f"{stage}.json",output)))
def score(p):
    answers={}
    for stage in ("shared","scratch"):
        require(read(D/f"{stage}.json")==dict(version=key(p),answers=sha(P/f"{stage}.json")),"lock")
        for size,v in read(P/f"{stage}.json").items():answers.setdefault(size,{}).update(v)
    summary={}
    for t in p["horizons"]:
        y=np.stack([label for _,label in samples(p,t)])
        actual=(y>0).astype(int)@(1<<np.arange(6))
        n=p["queries"]
        changed=actual[:,:n]!=actual[:,n:]
        out={}
        for size,arms in answers.items():
            row={}
            for arm,pred in arms.items():
                hit=actual==np.array(pred[str(t)])
                both=hit[:,:n]&hit[:,n:]
                row[arm]=dict(exact=float(hit.mean()),paired=float(both[changed].mean()),by_world=dict(zip(WORLDS,hit.mean(1).reshape(-1,4).mean(1).tolist())),systems=hit.mean(1).tolist())
            out[size]=row
            print(t,size,{k:round(v["exact"],4)for k,v in row.items()})
        summary[t]=out
    seal(D/"scores.json",summary)
if __name__=="__main__":
    p=plan()
    if sys.argv[1]=="grade":score(p)
    elif sys.argv[1]!="design":run(p,sys.argv[1])
