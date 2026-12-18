"""Keep learned conditional rules only after a full observational replay.
Unverified proposals cannot modify the frozen forecast in this candidate.
"""
import numpy as np
import torch
from .recurrent_runtime import Recurrent,particles,STATES,local,form,read_logits,forecast,feasible
from .recurrent_verify import challenge
from forma.paths import require

class Verified(Recurrent):
    @torch.no_grad()
    def predict(self,x,z,r,q,controls=False):
        for v in (x,z,r,q):require(np.isin(v,[-1,1]).all(),"signed values only")
        b=len(x)
        require(x.shape==(b,32,12)and z.shape==(b,32,8)and r.shape==(b,32,2)and q.shape==(b,8,12),"dimensions")
        f,e=self.features.build(x,z,q)
        base=self.features.base
        context=form(base,torch.tensor(z,dtype=torch.float32),torch.tensor(r,dtype=torch.float32))
        grid=torch.tensor(STATES,dtype=torch.float32).repeat(b,1,1)
        rating=read_logits(base,context,grid).sigmoid().numpy()
        results=[]
        confirmed=f.clone()
        approved=[]
        for i,(a,h,v,u)in enumerate(zip(x,z,r,q)):
            partial=bool(f[i,:,:,3].max()>0 and f[i,:,:,3].min()<1)
            proposal=challenge(a,h,u) if partial else None
            if proposal is not None:
                confirmed[i,:,:,2]=torch.tensor(proposal,dtype=f.dtype)
            approved.append(proposal is not None or bool((f[i,:,:,3]==1).all()))
        revised=self.cores["active"](confirmed,e)[-1].numpy()
        for i,(a,h,v,u)in enumerate(zip(x,z,r,q)):
            old=f[i,:,:,0].numpy()
            new=revised[i] if approved[i] else old
            values=(.75*(local(h,v,STATES)[0]+1)/2+.25*rating[i]).prod(1)
            valid=feasible(a,h,u)
            row={"verified":forecast(new,valid,values)}
            if controls:
                row["frozen"]=forecast(old,valid,values)
                fixed=old+confirmed[i,:,:,2].numpy()*6 if approved[i]else old
                row["fixed"]=forecast(fixed,valid,values)
            results.append((row,approved[i]))
        return results

if __name__=="__main__":
    import json,sys
    from pathlib import Path
    torch.set_num_threads(1)
    data=json.loads(Path(sys.argv[1]).read_bytes())
    policy=Verified()
    row,used=policy.predict(*(np.asarray(data[k])[None]for k in ["x","z","r","q"]))[0]
    scores,states=row["verified"]
    action=int(scores.argmax())
    print(json.dumps(dict(choice=action,scores=scores.tolist(),predicted=states[action].astype(int).tolist(),
        transition_used=used),indent=2))
