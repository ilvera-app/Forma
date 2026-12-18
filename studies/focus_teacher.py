"""Training from observed operations and real fit examples. No access to new libraries."""
from collections import Counter
import sys,random,math,time,warnings
import numpy as np
from forma import focus_search as s, apprentice as a
from forma.paths import *
from forma.mind import pack
from .outside import TEST,OUT as OLD
from .focus_sources import LOCAL,OUT

W=4
TASKS=4800
def examples():
    f=TEST/"learn.json"
    require(sha(f)==read(OLD/"data.json")["train"],"Different fit pool")
    return read(f)


def world(i):
    rng=random.Random(833092+i)
    def number():return rng.randint(-7,12)
    def real():return rng.randint(-23,34)/rng.choice([2.,3.,5.])
    def word():return "".join(rng.choices(letters,k=rng.randint(0,8)))
    def single():return rng.choice(letters)
    def flag():return bool(rng.randint(0,1))
    letters=rng.choice(("pqrUvn:","_ xY-","890123","abcABC"," aAZ109,"))
    def series():return [number()for _ in range(rng.randrange(8))]
    def tokens():return [word() for _ in range(rng.randrange(6))]
    fields=rng.choice(((number,),(real,),(word,),(word,),(flag,flag),(number,number),(number,number,number),
             (word,number),(word,single),(word,word),(series,),(series,number),(tokens,),(series,series),
             (word,single,single),(single,number,word),(word,number,number),(series,number,number)))
    xs=[[f()for f in fields]for _ in range(10)]
    pool=a.initial(xs)
    seen={canonical(col)for _,col,_ in pool}
    for depth in range(rng.choice((1,1,1,2,2,3))):
        actions=list(s.legal(pool,len(pool)-1 if depth else 0))
        rng.shuffle(actions)
        for j,parts in actions[:140]:
            t=a.Expr(s.NAMES[j],tuple(pool[k][0]for k in parts))
            obs=a.simulate(t,parts,pool)
            if not obs or len(set(map(canonical,obs[1])))<2 or canonical(obs[1])in seen:continue
            if len(canonical(obs[1]))>1500:continue
            seen.add(canonical(obs[1]));pool.append(obs);break
        else:break
    if len(pool)==len(fields):return
    return list(zip(xs,pool[-1][1])),pool[-1][0]


def labels(t):
    target=np.zeros((2,len(s.NAMES)),dtype="f")
    if t.args:
        target[1,s.IDS[t.name]]=1
        def visit(t):
            if t.args:
                target[0,s.IDS[t.name]]=1
                for c in t.args:visit(c)
        visit(t)
    return target


def collect(part):
    cases=examples()
    x=[];y=[];mass=[];lst=[]
    for i in range(part,TASKS,W):
        trial=world(i)
        if not trial:continue
        rows,t=trial
        if key(rows[0][0])==key(rows[1][0]):continue
        x.append(s.features(rows[:2]));y.append(labels(t));mass.append(1.)
        lst.append([i,rows])
    real=0
    for i,(_,__,rows)in enumerate(cases):
        if i%W!=part or len(rows[0][0])>4:continue
        candidates,_=a.search(rows)
        if not candidates or not candidates[0].args:continue
        for offset in range(min(3,len(rows))):
            selected=(rows[offset:]+rows[:offset])[:2]
            x.append(s.features(selected));y.append(labels(candidates[0]));mass.append(2.)
            real+=1
    dest=LOCAL/f"actions-{part}.npz"
    pack(dest,x=x,y=y,mass=mass)
    print(part,len(lst),real,seal(OUT/f"actions-{part}.json",dict(data=sha(dest),script=sha(__file__),
           runtime=sha(s.__file__),real=real,scenarios=seal(LOCAL/f"scenarios-{part}.json",lst))),flush=True)


def fit():
    import torch
    torch.set_num_threads(1);torch.manual_seed(1761)
    data=[]
    for i in range(W):
        f=LOCAL/f"actions-{i}.npz"
        m=read(OUT/f"actions-{i}.json")
        require(m["data"]==sha(f)and m["runtime"]==sha(s.__file__)and m["script"]==sha(__file__),"Changed corpus")
        with np.load(f,allow_pickle=False)as v:data.append([v[k]for k in ("x","y","mass")])
    x,y,m=[np.concatenate(z).astype("f")for z in zip(*data)]
    mean=x.mean(0);scale=1/np.maximum(.16,x.std(0))
    xx=torch.tensor((x-mean)*scale);yy=torch.tensor(y);mm=torch.tensor(m)
    net=torch.nn.Sequential(torch.nn.Linear(x.shape[1],112),torch.nn.ReLU(),torch.nn.Linear(112,y.shape[1]*y.shape[2]))
    opt=torch.optim.AdamW(net.parameters(),lr=.004,weight_decay=.012)
    logs=[]
    for epoch in range(29):
        if epoch==20:opt.param_groups[0]["lr"]=.001
        losses=[]
        for idx in torch.randperm(len(x)).split(96):
            z=net(xx[idx]).reshape(-1,2,len(s.NAMES))
            targets=yy[idx]
            point=-(targets*z.log_softmax(2)).sum(2)/targets.sum(2).clamp(min=1)
            loss=(point.mean(1)*mm[idx]).mean()
            opt.zero_grad();loss.backward();opt.step();losses.append(float(loss.detach()))
        logs.append(float(np.mean(losses)))
    a0,b,c,d=[v.detach().numpy()for v in net.parameters()]
    f=LOCAL/"actions.npz"
    pack(f,mean=mean,scale=scale,a=a0.T,b=b,c=c.T,d=d)
    with np.load(f,allow_pickle=False)as v:
        err=np.abs(s.weights(v,x[0]).ravel()-net(xx[0]).detach().numpy()).max()
    require(err<.0002,"Mismatched policy")
    print(len(x),logs[0],logs[-1],seal(OUT/"action-model.json",dict(files=[sha(OUT/f"actions-{i}.json")for i in range(W)],
         teacher=sha(__file__),runtime=sha(s.__file__),model=sha(f),lessons=len(x),loss=logs,parity=float(err))))
if __name__=="__main__":
    warnings.filterwarnings("ignore")
    fit()if sys.argv[1]=="fit"else collect(int(sys.argv[1]))
