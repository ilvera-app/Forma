"""Independent test of teacher improvement beyond the first admission and after restart."""
from evaluation.steady_fit import Steady,D,P,torch,draw
from evaluation.tensor_trial import Fixed
from discovery.tensor_process import F
from forma.paths import *
import secrets,numpy as np

def run():
    path=D/"trial.json"
    torch.set_num_threads(2)
    if not path.exists():
        seal(path,dict(seed=secrets.randbits(51)+(1<<59),n=512,owner=sha(__file__),history=sha(D/"log.json"),
            goal="Final vs first deployed checkpoint. Require >5 points of exact effect gain, report every lost win. Unseen widths."))
    s=read(path)
    require(s["owner"]==sha(__file__)and s["history"]==sha(D/"log.json"),"versions")
    models={"fixed":Fixed()}
    for j,c in enumerate(read(D/"log.json"),1):
        f=P/f"{j}.pt"
        require(sha(f)==c["sha"],"training")
        m=Steady.load(f)
        if c["accepted"] or j in (1,12):models[str(j)]=m.teacher
    models["student"]=m.student
    torch.manual_seed(s["seed"])
    out={}
    for d in (6,10,12):
        scores={k:[]for k in models}
        losses={k:[]for k in models}
        with torch.inference_mode():
            for _ in range(s["n"]//32):
                x,y,q,z=draw(32,d=d,c=6,b=32)
                # Only queries that are absent from this context, counted once.
                valid=~(x[:,:,None]==q[:,None]).all(3).any(1)
                valid&=~(q[:,:,None]==q[:,None]).all(3).tril(-1).any(2)
                for k,model in models.items():
                    v=model(x,y,q)[valid]*z[valid]
                    scores[k].append((v>0).all(-1))
                    losses[k].append(F.softplus(-v).mean(1))
        previous=torch.cat(scores["1"])
        result={}
        for k,r in scores.items():
            v=torch.cat(r)
            result[k]=dict(hit=int(v.sum()),n=len(v),rate=float(v.float().mean()),loss=float(torch.cat(losses[k]).mean()),
                gains=int((v&~previous).sum()),lost=int((~v&previous).sum()))
        out[str(d)]=result
        print(d,{k:round(z["rate"],4)for k,z in result.items()})
    seal(D/"scores.json",out)
if __name__=="__main__":run()
