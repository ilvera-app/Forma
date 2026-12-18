"""Independent stream from the practice distribution. Discard duplicate or exposed queries."""
from evaluation.plastic_fit import D,P,Stream,produce,torch
from discovery.continual_core import accuracy,F
from forma.paths import read,seal,sha,require,key
import secrets

@torch.inference_mode()
def measure(folder=D,weights=P,learner=Stream):
    path=folder/"transfer-plan.json"
    torch.set_num_threads(2)
    if not path.exists():
        seal(path,dict(seed=secrets.randbits(51)+(1<<59),n=512,training=sha(folder/"log.json"),
                    owner=sha(__file__),goal="Compare exact predicted vector and loss after every stage, excluding queries already in context."))
    s=read(path)
    require(s["training"]==sha(folder/"log.json") and s["owner"]==sha(__file__),"version")
    models={"frozen":learner().net.eval()}
    for j,r in enumerate(read(folder/"log.json")):
        f=weights/f"step-{j}.pt"
        require(sha(f)==r["version"],"training")
        models[str(j)]=learner.load(f).net.eval()
    torch.manual_seed(s["seed"])
    exact={k:[] for k in models}
    losses={k:[] for k in models}
    for stage in range(4):
        for j in range(0,s["n"],32):
            x,z,q,y=produce(32,stage)
            keep=~(q[:,:,None]==x[:,None]).all(-1).any(-1)
            keep&=~(q[:,:,None]==q[:,None]).all(-1).tril(-1).any(-1)
            for name,m in models.items():
                v=m(x,z,q)
                exact[name].append(accuracy(v,y)[keep])
                losses[name].append(F.softplus(-v*y).mean(-1)[keep])
    old=torch.cat(exact["frozen"])
    out={}
    for k in models:
        b=torch.cat(exact[k])
        out[k]=dict(exact=int(b.sum()),n=len(old),rate=float(b.float().mean()),
                 wins=int((b&~old).sum()),losses=int((~b&old).sum()),logloss=float(torch.cat(losses[k]).mean()))
    seal(folder/"transfer-scores.json",dict(version=key(s),scores=out))
    print(out["frozen"],out[k])
if __name__=="__main__":measure()
