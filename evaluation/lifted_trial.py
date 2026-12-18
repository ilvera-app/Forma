from .terminal_test import *
from discovery.latent_transition import Lifted
from discovery.terminal import F
R=D/"lifted"
G=P/"lifted"
def plan(s):
    f=R/"design.json"
    files=[sha(__file__),sha(HOME/"discovery/latent_transition.py"),key(s)]
    if not f.exists():
        seal(f,dict(files=files,systems=[[name,secrets.randbits(51)+(1<<52)]for name in WORLDS for _ in range(6)],
            steps=2000,test=[1,12,24],training=s["training"],examples=s["examples"],
            goal="Independent replication from scratch vs previous product, identical endpoint training. Require 5 points at 12 steps and no family loss.",
            n=256,seeds={str(t):[secrets.randbits(51)+(1<<55)for _ in range(len(WORLDS)*6)]for t in [1,12,24]}))
    p=read(f)
    require(p["files"]==files,"version")
    return p
def train(p,mode):
    torch.set_num_threads(3)
    data={t:tensors([(*x,y)for name,identity in p["systems"]for x,y in [draw(name,identity,identity+t,p["examples"],t)]])for t in p["training"]}
    torch.manual_seed(23962)
    n=len(p["systems"])
    net=Lifted(n,6,4)if mode=="lifted"else Terminal(n,6,4,"product")
    opt=torch.optim.AdamW(net.parameters(),lr=.014)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,p["steps"],eta_min=.001)
    for j in range(p["steps"]):
        x,a,y=data[sorted(data)[j%len(data)]]
        ids=torch.randint(x.shape[1],(96,))
        loss=F.softplus(-net(x[:,ids],a[:,ids])*y[:,ids]).mean((1,2)).sum()
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
    f=G/f"{mode}.pt"
    buf=io.BytesIO()
    torch.save(net.state_dict(),buf)
    atomic(f,buf.getvalue())
    out={}
    with torch.inference_mode():
        for t in p["test"]:
            x,a=tensors([inputs for inputs,_ in samples(p,p,t)])
            out[t]=pack(net(x,a).numpy())
    seal(R/f"{mode}.json",dict(model=sha(f),spec=key(p),pred=seal(G/f"{mode}.json",out)))
def grade(p):
    predictions={}
    for mode in ("lifted","product"):
        require(read(R/f"{mode}.json")==dict(model=sha(G/f"{mode}.pt"),spec=key(p),pred=sha(G/f"{mode}.json")),"changed")
        predictions[mode]=read(G/f"{mode}.json")
    report={}
    for t in p["test"]:
        truth=np.asarray(pack(np.stack([v for _,v in samples(p,p,t)])))
        n=p["n"]
        changed=truth[:,:n]!=truth[:,n:]
        out={}
        for name,rows in predictions.items():
            hit=truth==np.array(rows[str(t)])
            both=hit[:,:n]&hit[:,n:]
            out[name]=dict(exact=float(hit.mean()),both_changed=float(both[changed].mean()),both_stable=float(both[~changed].mean()),
                 per_system=hit.mean(1).tolist(),per_family=dict(zip(WORLDS,hit.mean(1).reshape(-1,6).mean(1).tolist())))
            print(t,name,out[name]["exact"],out[name]["both_changed"],{k:round(v,3)for k,v in out[name]["per_family"].items()if v<.998})
        report[t]=out
    seal(R/"scores.json",report)
if __name__=="__main__":
    p=plan(design())
    if sys.argv[1]=="grade":grade(p)
    elif sys.argv[1]!="design":train(p,sys.argv[1])
