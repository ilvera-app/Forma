"""Privileged diagnostics only. Never used as candidates, training or promotion data."""
from .shared_score import protocol,jobs,case,load_joint,DOMAINS
from discovery.concept_policy import p as estimate
from forma.paths import *
import numpy as np,torch
@torch.inference_mode()
def diagnose():
    torch.set_num_threads(1)
    model=load_joint()
    records=[]
    tasks=list(jobs(protocol()))
    for i in range(0,len(tasks),32):
        batch=tasks[i:i+32]
        rows=[case(*j) for j in batch]
        x,z,r,q=map(np.stack,zip(*(a for a,_ in rows)))
        s,w=map(np.stack,zip(*(b for _,b in rows)))
        args=[torch.tensor(a,dtype=torch.float32)for a in [x,z,r,q]]
        m,pipe,direct,combo,_=model.predict(*args)
        def pick(prob):return prob.prod(-1).argmax(1)
        options={k:pick(v.sigmoid().numpy())for k,v in [("direct",direct),("pipeline",pipe),("joint",combo)]}
        options["true_effects"]=pick(estimate(model,z,r,s))
        options["true_effects_nearest"]=np.einsum("bqd,bnd->bqn",s,z).max(-1).argmax(1)
        for count in (8,16):
            alt=model.predict(*(v[:,:count]for v in args[:3]),args[-1])[3]
            options[str(count)+"_rows"]=pick(alt.sigmoid().numpy())
        pred=m.numpy()>0
        for j,(k,seed) in enumerate(batch):
            result={key:int(w[j,a[j]].all())for key,a in options.items()}
            records.append(dict(domain=k,**result,bit_accuracy=float((pred[j]==(s[j]>0)).mean()),
                candidates_with_seen_effect=int((s[j,:,None]==z[j,None]).all(-1).any(-1).sum())))
    totals={}
    for k in (*DOMAINS,"all"):
        rows=[v for v in records if k=="all"or k==v["domain"]]
        totals[k]={a:round(float(np.mean([v[a]for v in rows])),5)for a in rows[0] if a!="domain"}
        print(k,totals[k])
    seal(HOME/"results/shared-comparison/privileged.json",dict(totals=totals,ledger=records))
if __name__=="__main__":diagnose()
