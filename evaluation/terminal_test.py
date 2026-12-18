from .terminal_fit import *
import sys
def spec(s):
    path=D/"audit.json"
    if not path.exists():
        seal(path,dict(model=key(s),grader=sha(__file__),n=256,
            seeds={str(t):[secrets.randbits(51)+(1<<54)for _ in s["systems"]]for t in s["test"]}))
    v=read(path)
    require(v["model"]==key(s)and v["grader"]==sha(__file__),"version")
    return v
def samples(s,p,t):
    for (name,i),seed in zip(s["systems"],p["seeds"][str(t)],strict=True):
        yield draw(name,i,seed,p["n"],t,True)
def loadnet(s,mode,j):
    file=P/f"{mode}-{j}.pt"
    require(read(D/f"{mode}-{j}.json")==dict(digest=sha(file),protocol=key(s)),"weights")
    net=Terminal(len(s["systems"]),6,4,mode)
    net.load_state_dict(torch.load(file,weights_only=True,map_location="cpu"))
    return net.eval()
def pack(y):return ((y>0).astype(int)@(1<<np.arange(6))).tolist()
@torch.no_grad()
def run(s,p):
    torch.set_num_threads(3)
    output={}
    for t in s["test"]:
        x,a=tensors([inputs for inputs,_ in samples(s,p,t)])
        output[t]={}
        for mode in MODES:
            for j in [200,800,s["steps"]]:
                output[t][mode+str(j)]=pack(loadnet(s,mode,j)(x,a).numpy())
    seal(D/"lock.json",dict(protocol=key(p),pred=seal(P/"pred.json",output)))
def score(s,p):
    require(read(D/"lock.json")==dict(protocol=key(p),pred=sha(P/"pred.json")),"lock")
    output=read(P/"pred.json")
    report={}
    for t in s["test"]:
        y=np.stack([label for _,label in samples(s,p,t)])
        actual=np.asarray(pack(y))
        n=p["n"]
        changed=actual[:,:n]!=actual[:,n:]
        out={}
        for tag,pred in output[str(t)].items():
            hit=actual==np.asarray(pred)
            pair=hit[:,:n]&hit[:,n:]
            out[tag]=dict(exact=float(hit.mean()),both_changed=float(pair[changed].mean()),both_stable=float(pair[~changed].mean()),
              per_system=hit.mean(1).tolist(),per_family=dict(zip(WORLDS,hit.mean(1).reshape(-1,4).mean(1).tolist())))
        report[t]=out
        print(t,{k:round(v["exact"],4)for k,v in out.items()})
    seal(D/"scores.json",report)
if __name__=="__main__":
    s=design()
    p=spec(s)
    if sys.argv[1]=="run":run(s,p)
    if sys.argv[1]!="design":score(s,p)
