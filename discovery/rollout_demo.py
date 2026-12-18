"""Use an observation history to simulate a sequence without intermediate feedback."""
from pathlib import Path
import json,sys
from .experience_mind import ExperienceMind,fit,particles,torch,np,require

def rollout(model,x,z,initial,events):
    x,z,now,events=[np.asarray(a,float)for a in (x,z,initial,events)]
    require(x.shape==(len(z),12) and z.shape==(len(x),8) and len(x)>=21,"transition examples")
    require(now.shape==(8,)and events.ndim==2 and events.shape[1]==4,"eight state bits and four event bits")
    require(all(np.isin(a,[-1.,1.]).all()for a in [x,z,now,events]),"signed values required")
    book=fit(x,z)
    out=[]
    for event in events:
        q=np.r_[now,event][None]
        arms,_=model.effects(x[None],z[None],q[None],[book])
        _,_,state,miss=particles(x,z,q,arms["adaptive"][0],64)
        now=state[0]
        out.append(dict(state=now.astype(int).tolist(),constraint_fallback=bool(miss[0])))
    return out

if __name__=="__main__":
    torch.set_num_threads(1)
    data=json.loads(Path(sys.argv[1]).read_bytes())
    print(json.dumps(rollout(ExperienceMind(),**data),indent=2))
