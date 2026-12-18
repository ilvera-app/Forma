"""Measure sample efficiency and trajectory fidelity at matched gradient budgets."""
from .terminal_audit import trajectory
from .lifted_trial import Lifted,tensors,draw,WORLDS,torch,F,HOME,STATE,seal,sha,read,key,require,pack
import secrets,numpy as np,sys
D=HOME/"results/terminal/curve"
P=STATE/"terminal/curve"
def design():
    path=D/"design.json"
    files=[sha(__file__),sha(HOME/"discovery/latent_transition.py"),sha(HOME/"evaluation/terminal_owner.py")]
    if not path.exists():
        seal(path,dict(files=files,systems=[[name,secrets.randbits(51)+(1<<57)]for name in WORLDS for _ in range(2)],
            sizes=[32,128,512,2048,4096],n=128,steps=1600,seed=61971))
    p=read(path)
    require(p["files"]==files,"version")
    return p
def train(p):
    torch.set_num_threads(3)
    sizes=p["sizes"]
    worlds=p["systems"]
    data={t:tensors([(*x,y)for name,identity in worlds for x,y in [draw(name,identity,identity+t,1024,t)]])for t in range(3,7)}
    torch.manual_seed(p["seed"])
    m=len(worlds)
    net=Lifted(m*len(sizes),6,4)
    with torch.no_grad():
        for v in net.parameters():v.copy_(v[:m].repeat(len(sizes),*([1]*(v.ndim-1))))
    opt=torch.optim.AdamW(net.parameters(),lr=.014)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,p["steps"],eta_min=.001)
    for j in range(p["steps"]):
        ids=torch.rand(64)
        ind=(torch.tensor(sizes)[:,None]/4*ids).long()
        x,a,y=[v.permute(1,0,*range(2,v.ndim))[ind].transpose(1,2).flatten(0,1)for v in data[3+j%4]]
        loss=F.softplus(-net(x,a)*y).mean((1,2)).sum()
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
    with torch.no_grad():
        x,a=tensors([trajectory(k,i,i+8888,p["n"],12)[0]for k,i in worlds])
        x=x.repeat(len(sizes),1,1)
        a=a.repeat(len(sizes),1,1,1)
        out=pack(torch.stack([net(x,a[:,:,:t])for t in range(1,13)],2).numpy())
    seal(D/"lock.json",dict(version=key(p),answers=seal(P/"answers.json",out)))
def grade(p):
    require(read(D/"lock.json")==dict(version=key(p),answers=sha(P/"answers.json")),"lock")
    truth=np.array(pack(np.stack([trajectory(k,i,i+8888,p["n"],12)[1]for k,i in p["systems"]])))
    pred=np.array(read(P/"answers.json")).reshape(-1,*truth.shape)
    out={}
    for n,h in zip(p["sizes"],pred==truth,strict=True):
        out[n]=dict(one=float(h[:,:,0].mean()),final=float(h[:,:,-1].mean()),full=float(h.all(-1).mean()))
    print(out)
    seal(D/"scores.json",out)
if __name__=="__main__":
    s=design()
    if sys.argv[1]=="run":train(s)
    grade(s)
