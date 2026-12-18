from .lifted_trial import *
from .terminal_audit import trajectory
def compare():
    torch.set_num_threads(3)
    p=plan(design())
    records=read(R/"scores.json")["12"]
    diff=(np.array(records["lifted"]["per_system"])-records["product"]["per_system"]).reshape(-1,6)
    rng=np.random.default_rng(5871)
    within=diff[np.arange(len(diff))[None,:,None],rng.integers(6,size=(5000,*diff.shape))].mean((1,2))
    across=diff.mean(1)[rng.integers(len(diff),size=(5000,len(diff)))].mean(1)
    def cases():
        for name,identity in p["systems"]:
            yield trajectory(name,identity,identity+11199,128,12)
    start,events=tensors([x for x,_ in cases()])
    answers={}
    with torch.inference_mode():
        for mode in ("product","lifted"):
            n=len(p["systems"])
            net=Lifted(n,6,4)if mode=="lifted"else Terminal(n,6,4,"product")
            path=G/f"{mode}.pt"
            require(read(R/f"{mode}.json")["model"]==sha(path),"frozen")
            net.load_state_dict(torch.load(path,weights_only=True,map_location="cpu"))
            answers[mode]=pack(torch.stack([net(start,events[:,:,:j])for j in range(1,13)],2).numpy())
    seal(R/"path-lock.json",dict(version=sha(__file__),pred=seal(G/"path.json",answers)))
    truth=np.array(pack(np.stack([z for _,z in cases()])))
    report=dict(within=np.quantile(within,[.025,.975]).tolist(),across=np.quantile(across,[.025,.975]).tolist())
    for k,v in answers.items():
        hit=truth==v
        report[k]=dict(final=float(hit[:,:,-1].mean()),full=float(hit.all(2).mean()),each=hit.mean((0,1)).tolist())
    print(report)
    seal(R/"audit.json",report)
if __name__=="__main__":compare()
