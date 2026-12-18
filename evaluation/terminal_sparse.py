"""Same architecture and data. Discourage nonessential causal edges during fitting."""
from evaluation.terminal_curve import *
from discovery.terminal import F
from evaluation.terminal_general import design as base,case,encode,weights,Metric,neural,load_joint,DOMAINS
R=D.parent/"sparse"
G=P.parent/"sparse"
def plan():
    f=R/"design.json"
    files=[sha(__file__),sha(HOME/"discovery/latent_transition.py"),key(base())]
    if not f.exists():
        seal(f,dict(files=files,systems=[[name,secrets.randbits(51)+(1<<59)]for name in WORLDS for _ in range(3)],
            sizes=[32,128,512],n=160,steps=800,seed=13917,primary="Sparse vs dense on exact outcomes after 12 steps. Fresh V1 vs frozen joint.",
            general=dict(original=base()["jobs"]["original"],blind=[[w,secrets.randbits(51)+(1<<58)]for w in DOMAINS for _ in range(256)])))
    p=read(f)
    require(p["files"]==files,"changed")
    return p
def penalty(net):
    # Each row of the transition should depend on few inputs. Coefficients and dependencies are learned.
    return net.mix.w.abs().sum((1,2))*.0025+net.out.w.abs().sum((1,2))*.003+net.bias.w.square().sum((1,2))*.0005
def shrink_model(m):
    with torch.no_grad():
        m.mix.w.mul_(.22)
        m.out.w.mul_(.15)
def train_curve(p):
    torch.manual_seed(p["seed"])
    worlds=p["systems"]
    sizes=p["sizes"]
    data={t:tensors([(*x,y)for name,identity in worlds for x,y in [draw(name,identity,identity+t,128,t)]])for t in range(3,7)}
    start,events=tensors([trajectory(k,i,i+8888,p["n"],12)[0]for k,i in worlds])
    m=len(worlds)
    result={}
    for mode in ("dense","sparse"):
        torch.manual_seed(p["seed"])
        net=Lifted(m*len(sizes),6,4)
        with torch.no_grad():
            for v in net.parameters():v.copy_(v[:m].repeat(len(sizes),*([1]*(v.ndim-1))))
        if mode=="sparse":shrink_model(net)
        opt=torch.optim.AdamW(net.parameters(),lr=.014)
        sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,p["steps"],eta_min=.001)
        for j in range(p["steps"]):
            ids=torch.rand(48)
            ind=(torch.tensor(sizes)[:,None]/4*ids).long()
            x,a,y=[v.permute(1,0,*range(2,v.ndim))[ind].transpose(1,2).flatten(0,1)for v in data[3+j%4]]
            loss=F.softplus(-net(x,a)*y).mean((1,2)).sum()
            if mode=="sparse":loss=loss+penalty(net).sum()
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
        with torch.no_grad():
            result[mode]=pack(net(start.repeat(len(sizes),1,1),events.repeat(len(sizes),1,1,1)).numpy())
    seal(R/"curve.json",dict(version=key(p),answers=seal(G/"curve.json",result)))
def general(p):
    torch.manual_seed(p["seed"])
    judge=weights("metric",3000,Metric)
    original=load_joint()
    output={}
    for tag,jobs in p["general"].items():
        data=list(map(np.stack,zip(*(case(*j)[0]for j in jobs))))
        out=dict(prior=neural(original,data),sparse=[])
        for i in range(0,len(jobs),80):
            x,z,r,q=[torch.tensor(t[i:i+80],dtype=torch.float32)for t in data]
            m=Lifted(len(x),8,12)
            shrink_model(m)
            opt=torch.optim.AdamW(m.parameters(),lr=.025)
            def forward(a):return m(a.new_zeros(len(a),a.shape[1],8),a[:,:,None,:].expand(-1,-1,3,-1))
            for j in range(80):
                loss=F.softplus(-forward(x)*z).mean((1,2)).sum()+penalty(m).sum()
                opt.zero_grad()
                loss.backward()
                opt.step()
            with torch.no_grad():
                effect=forward(q)
                picks=judge.predict(z,r,r,torch.tanh(effect*.5)).sigmoid().prod(2).argmax(1)
                out["sparse"].extend(encode(int(j),v.numpy())for j,v in zip(picks,effect))
        output[tag]=out
    seal(R/"general.json",dict(version=key(p),answers=seal(G/"general.json",output)))
def score(p):
    for k in ("curve","general"):require(read(R/f"{k}.json")==dict(version=key(p),answers=sha(G/f"{k}.json")),"lock")
    truth=np.array(pack(np.stack([trajectory(k,i,i+8888,p["n"],12)[1][:,-1]for k,i in p["systems"]])))
    result={}
    for k,raw in read(G/"curve.json").items():
        hits=np.asarray(raw).reshape(-1,*truth.shape)==truth
        result[k]={n:float(h.mean())for n,h in zip(p["sizes"],hits,strict=True)}
    for name,arms in read(G/"general.json").items():
        truth=[case(*j)[1][1]for j in p["general"][name]]
        result[name]={k:sum(int(y[j].all())for (j,_),y in zip(v,truth,strict=True))for k,v in arms.items()}
    print(result)
    seal(R/"scores.json",result)
if __name__=="__main__":
    torch.set_num_threads(3)
    p=plan()
    if sys.argv[1]=="curve":train_curve(p)
    if sys.argv[1]=="general":general(p)
    if sys.argv[1]=="grade":score(p)
