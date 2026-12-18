"""Independent check of unseen trajectories and hidden-state fidelity after training."""
from .terminal_test import *
from .terminal_owner import step
def trajectory(name,identity,seed,n,length):
    rng=np.random.default_rng(seed)
    p=np.random.default_rng(identity)
    a=p.permutation(6)
    b=p.permutation(4)
    flip=p.integers(2,size=6).astype(bool)
    mask=p.integers(2,size=4).astype(bool)
    start=rng.integers(2,size=(n,6)).astype(bool)
    acts=rng.integers(2,size=(n,length,4)).astype(bool)
    current=start.copy()
    trace=[]
    for action in acts.transpose(1,0,2):
        current=step(name,current,action)
        trace.append(2.*(current[:,a]^flip)-1)
    return (2.*(start[:,a]^flip)-1,2.*(acts[:,:,b]^mask)-1),np.stack(trace,1)
@torch.inference_mode()
def run():
    torch.set_num_threads(3)
    s=design()
    v=spec(s)
    require(sha(P/"pred.json")==read(D/"lock.json")["pred"],"original")
    path=D/"path-design.json"
    if not path.exists():seal(path,dict(seeds=[secrets.randbits(51)+(1<<56)for _ in s["systems"]],code=sha(__file__),primary=key(v)))
    spec0=read(path)
    seal(D/"path-axis.json",dict(version=sha(__file__),original=key(spec0)))
    n=128
    def cases():
        for (k,i),seed in zip(s["systems"],spec0["seeds"],strict=True):yield trajectory(k,i,seed,n,12)
    start,events=tensors([x for x,_ in cases()])
    answers={}
    for mode in MODES:
        net=loadnet(s,mode,2000)
        answers[mode]=pack(torch.stack([net(start,events[:,:,:j])for j in range(1,13)],2).numpy())
    seal(D/"path-lock.json",dict(version=key(spec0),answers=seal(P/"path-pred.json",answers)))
    truth=np.array(pack(np.stack([z for _,z in cases()])))
    report={}
    for mode,pred in answers.items():
        hit=truth==pred
        report[mode]=dict(full=float(hit.all(2).mean()),final=float(hit[:,:,-1].mean()),by_step=hit.mean((0,1)).tolist(),
           terminal_only=float((hit[:,:,-1]&~hit.all(2)).mean()),by_family=dict(zip(WORLDS,hit.all(2).reshape(-1,4,n).mean((1,2)).tolist())))
        print(mode,report[mode]["full"],report[mode]["final"])
    seal(D/"path-scores.json",report)
if __name__=="__main__":run()
