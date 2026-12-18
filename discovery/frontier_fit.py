"""Population search on practice returns. Validation gate, replay and restart."""
from discovery.frontier import explore,memory
from discovery.path_value import *
import sys
ROOT=D/"frontier"

def tasks(seed,n):
    rng=np.random.default_rng(seed)
    net=restore()
    value=load_policy()
    out=[]
    for i in range(n):
        commands=rng.choice(16,4,replace=False)
        label=rng.permutation(256)if rng.random()<.5 else np.arange(256)
        step=rng.choice([1,2,4,8,32,128])
        raw=rng.integers(-step,step+1,(256,4))
        raw[:,0]=rng.integers(1,step+1,256)
        raw=np.take_along_axis(raw,rng.random(raw.shape).argsort(1),axis=1)
        table=np.empty_like(raw)
        table[label]=label[(np.arange(256)[:,None]+raw)%256]
        idx=rng.choice(1024,32,replace=False)
        obs=np.c_[idx//4,idx%4,table.ravel()[idx]].tolist()
        mu=compile_model(net,commands,obs)
        trial=[]
        for _ in range(4):
            start=int(label[rng.integers(12)])
            goal=int(label[rng.integers(12,169)])
            trial.append((start,goal,value.priorities(mu,goal)))
        out.append((table,obs,trial))
    return out

def evaluate(w,tasks):
    wins=cost=0
    for table,obs,trials in tasks:
        book=memory()
        for start,goal,v in trials:
            record,book=explore(start,goal,4,obs,book,lambda s,a:table[s,a],192,v,w)
            ok=record["path"]is not None
            wins+=ok
            cost+=len(record["calls"])if ok else 192
    return (wins,-cost)
def learn(j):
    path=ROOT/"protocol.json"
    files=[sha(__file__),sha(HOME/"discovery/frontier.py"),sha(D/"path-training.json")]
    if not path.exists():seal(path,dict(files=files,seeds=[secrets.randbits(51)for _ in range(4)]))
    p=read(path)
    require(p["files"]==files,"changed")
    seed=p["seeds"][j-1]
    rng=np.random.default_rng(seed)
    before=read(ROOT/f"{j-1}.json")["weights"]if j>1 else [1.,0.,0.,0.,0.,0.,0.,0.]
    pop=[before]+[(before+rng.normal(size=8)*[1,.75,3,3,1,3,6,.5]).tolist()for _ in range(14)]
    training=tasks(seed,16)
    candidate=max(pop,key=lambda w:evaluate(w,training))
    validation=tasks(seed+1,32)
    new=evaluate(candidate,validation)
    old=evaluate(before,validation)
    passed=new>old
    print(j,old,new,passed)
    seal(ROOT/f"{j}.json",dict(protocol=key(p),old=list(old),new=list(new),accepted=passed,
        candidate=candidate,weights=candidate if passed else before))
if __name__=="__main__":
    torch.set_num_threads(1)
    learn(int(sys.argv[1]))
