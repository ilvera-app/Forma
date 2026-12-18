"""New simulation families for a fixed learner. Only final observations are supplied."""
from evaluation.experience_replay import *
import time
NEW=("counter","greenhouse","mixer","scheduler","workflow","tally")
U=D/"unseen"
T=P/"unseen"
def transition(name,z,e):
    a,b,c,d,h,j=z.T
    i,k,r,s=e.T
    if name=="counter":
        v=(z@(1<<np.arange(6))+e@np.array([1,-1,2,-2]))%64
        return (v[:,None]>>np.arange(6)&1)>0
    if name=="greenhouse":
        # delayed lighting, pump and ventilation commands
        v=[i|a&~b,k&~c,r&~a,d&~s|b,a&~c,h&d]
    if name=="mixer":
        # shift register with feedback
        v=[j^a^i,a,b^k,c,d^r,h^s]
    if name=="scheduler":
        # priority between a new request and a previously waiting item
        v=[np.where(r,b,a|i),np.where(r,c,b),np.where(r,k,c),d|a&~s,d&~h,h|s]
    if name=="workflow":
        # A document can be amended, accepted, published and archived
        v=[i,a&k,b&~i,c&r,d|h&~s,s&h]
    if name=="tally":
        level=(z.sum(1)+i.astype(int)+k-2*r+s).clip(0,6)
        positions=np.roll(np.arange(6),2)
        return level[:,None]>positions
    return np.stack(v,1)
def sample(k,identity,n,t,paired):
    p=np.random.default_rng(identity)
    xi=p.permutation(6)
    ui=p.permutation(4)
    xf=p.integers(2,size=6).astype(bool)
    uf=p.integers(2,size=4).astype(bool)
    a=np.random.default_rng(identity+t+int(paired)*167)
    x=a.integers(2,size=(n,6)).astype(bool)
    e=a.integers(2,size=(n,t,4)).astype(bool)
    if paired:
        alt=e.copy()
        alt[np.arange(n),a.integers(t,size=n),a.integers(4,size=n)]^=True
        x=np.concatenate([x,x])
        e=np.concatenate([e,alt])
    z=x.copy()
    for event in e.transpose(1,0,2):z=transition(k,z,event)
    return (2.*(x[:,xi]^xf)-1,2.*(e[:,:,ui]^uf)-1),2.*(z[:,xi]^xf)-1
def protocol():
    f=U/"protocol.json"
    files=[sha(q)for q in [__file__,HOME/"discovery/consolidate.py",HOME/"discovery/experience.py",P/"0.pt",P/"2400.pt"]]
    if not f.exists():
        seal(f,dict(files=files,systems=[[name,secrets.randbits(51)+(1<<58)]for name in NEW for _ in range(10)],
            goal="32 episodes. 128 refinements. Require 5 points over both random-network and fresh control on final state at 12 steps. Report changed pairs.",n=128))
    s=read(f)
    require(s["files"]==files,"version")
    return s
def trial(s):
    torch.set_num_threads(2)
    episodes=[tensors([(*x,y)for k,i in s["systems"]for x,y in [sample(k,i,8,t,False)]])for t in range(3,7)]
    q=tensors([sample(k,i,s["n"],12,True)[0]for k,i in s["systems"]])
    answers={}
    for mode in ("scratch","cold","warm","permuted"):
        @torch.no_grad()
        def save(j,fn):
            answers[mode+str(j)]=((fn(*q)>0).long()@(1<<torch.arange(6))).tolist()
        data=episodes if mode!="permuted"else [(x,a,y.roll(1,1))for x,a,y in episodes]
        w=initialize(model(0 if mode=="cold"else 2400),data)
        torch.manual_seed(13008)
        net=seed_from(w,6,4)
        if mode=="scratch":
            with torch.no_grad():
                net.mix.w.normal_(0,.03)
                net.mix.b.zero_()
                net.memory.fill_(.75)
        save(0,net)
        consolidate(net,episodes,128,save,8954)
    seal(U/"lock.json",dict(version=key(s),answers=seal(T/"answers.json",answers)))
def grade(s):
    require(read(U/"lock.json")==dict(version=key(s),answers=sha(T/"answers.json")),"lock")
    y=np.stack([sample(k,i,s["n"],12,True)[1]for k,i in s["systems"]])
    truth=(y>0).astype(int)@(1<<np.arange(6))
    n=s["n"]
    diff=truth[:,:n]!=truth[:,n:]
    out={}
    for arm,raw in read(T/"answers.json").items():
        ok=truth==raw
        both=ok[:,:n]&ok[:,n:]
        out[arm]=dict(exact=float(ok.mean()),changed=float(both[diff].mean()),
            worlds=dict(zip(NEW,ok.mean(1).reshape(len(NEW),-1).mean(1).tolist())),systems=ok.mean(1).tolist())
        print(arm,round(ok.mean(),4),round(both[diff].mean(),4))
    seal(U/"scores.json",out)
if __name__=="__main__":
    s=protocol()
    if sys.argv[1]=="run":trial(s)
    grade(s)
