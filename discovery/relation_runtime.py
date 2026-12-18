"""Frozen inference. Exactly one estimator and one decision rule across all cases."""
import numpy as np
import torch
from forma.paths import require
from .relation_model import STATES,features,feasible,forecast,local,load,load_joint
from .concept_policy import form,read_logits

class RelationMind:
    def __init__(self):
        self.base=load_joint()
        self.refine=load(16)

    @torch.inference_mode()
    def predict(self,x,z,r,q,controls=False):
        x,z,r,q=(np.asarray(a,dtype=np.float32)for a in (x,z,r,q))
        require(x.ndim==3 and q.ndim==3,"expected batch, row, channel")
        b,n,d=x.shape
        require(b>0 and n>=8 and d==12 and q.shape[0]==b and q.shape[1]>0 and q.shape[2]==d
            and z.shape==(b,n,8)and r.shape==(b,n,2),"wrong dimensions")
        require(all(np.isin(v,[-1.,1.]).all()for v in [x,z,r,q]),"expected signed binary data")
        tx,tz,tr,tq=map(torch.from_numpy,(x,z,r,q))
        grid=torch.tensor(STATES,dtype=torch.float32).repeat(b,1,1)
        if controls:
            effects,_,_,combo,_=self.base.predict(tx,tz,tr,tq)
        else:
            effects=read_logits(self.base,form(self.base,tx,tz),tq)
        rating=read_logits(self.base,form(self.base,tz,tr),grid).sigmoid().numpy()
        logits=effects.numpy()
        results=[]
        for i,(a,h,v,u)in enumerate(zip(x,z,r,q)):
            a,h,v,u=[t.astype(float)for t in (a,h,v,u)]
            f=features(a,h,u,np.tanh(logits[i]/2))
            sparse=(local(h,v,STATES)[0]+1)/2
            utility=(.75*sparse+.25*rating[i]).prod(1)
            mask=feasible(a,h,u)
            ref=self.refine(torch.tensor(f,dtype=torch.float32)).numpy()
            rank,state=forecast(ref,mask,utility)
            item=dict(scores=rank,choice=int(rank.argmax()),state=state,
                      allowed=mask.sum(1))
            if controls:
                old=combo[i].sigmoid().prod(1).numpy()
                fixed=2*np.arctanh(np.clip(f[:,:,:4].mean(2),-.995,.995))
                item.update(original=(old,np.where(logits[i]>0,1,-1)),
                    fixed=forecast(fixed,mask,utility))
            results.append(item)
        return results

if __name__=="__main__":
    import json,sys
    from pathlib import Path
    torch.set_num_threads(1)
    data=json.loads(Path(sys.argv[1]).read_bytes())
    rows=RelationMind().predict(**{k:np.asarray(data[k])[None]for k in ["x","z","r","q"]})
    r=rows[0]
    print(json.dumps(dict(choice_zero_based=r["choice"],scores=r["scores"].tolist(),
        predicted_effect=r["state"][r["choice"]].astype(int).tolist(),
        plausible_states=r["allowed"].tolist()),indent=2))
