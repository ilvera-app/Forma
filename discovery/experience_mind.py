"""Shared inference for one decision and free-running trajectory tests."""
from .transition_train import restore,fit,predict,context,D as TRAIN
from .recurrent_candidate import Verified,challenge,torch,np,form,read_logits,forecast,feasible,STATES,local,particles
from forma.paths import read,require

class ExperienceMind(Verified):
    def __init__(self):
        super().__init__()
        self.trust=restore(4)
        self.early=restore(1)
        self.enabled=read(TRAIN/"round-4.json")["enabled"]
        self.first=read(TRAIN/"round-1.json")["enabled"]

    @torch.no_grad()
    def effects(self,x,z,q,books=None):
        require(x.ndim==3 and q.ndim==3 and x.shape[2]==q.shape[2]==12 and z.shape==(*x.shape[:2],8)
            and x.shape[0]==q.shape[0] and x.shape[1]>=21,"observation size")
        require(all(np.isin(v,[-1,1]).all()for v in [x,z,q]),"expected signed binary channels")
        f,e=self.features.build(x,z,q)
        if books is None:books=[fit(a,b)for a,b in zip(x,z)]
        design=[]
        approved=[]
        for i,(a,h,u,book)in enumerate(zip(x,z,q,books,strict=True)):
            design.append(context(f[i].numpy(),*predict(book,u),len(a)))
            partial=bool(f[i,:,:,3].max()>0 and f[i,:,:,3].min()<1)
            proposal=challenge(a,h,u) if partial else None
            if proposal is not None:f[i,:,:,2]=torch.tensor(proposal,dtype=f.dtype)
            approved.append(proposal is not None or bool((f[i,:,:,3]==1).all()))
        d=torch.tensor(np.stack(design))
        original=f[...,0].numpy()
        accepted=np.asarray(approved)[:,None,None]
        learned=self.cores["active"](f,e)[-1].numpy()
        advanced=self.trust(d).numpy()if self.enabled else original
        prior=self.early(d).numpy()if self.first else original
        return dict(frozen=original,ordered=np.where(accepted,learned,original),
            adaptive=np.where(accepted,learned,advanced),early=np.where(accepted,learned,prior),
            uniform=np.where(accepted,learned,(original+d[...,1].numpy())*.5),
            transition_only=d[...,1].numpy()),approved

    @torch.no_grad()
    def decide(self,x,z,r,q,small=False):
        x,z,r,q=[np.asarray(a,dtype=float)for a in (x,z,r,q)]
        require(r.shape==(*x.shape[:2],2)and np.isin(r,[-1,1]).all(),"judgment size")
        scores,flags=self.effects(x,z,q)
        base=self.features.base
        ctx=form(base,torch.tensor(z,dtype=torch.float32),torch.tensor(r,dtype=torch.float32))
        if small:
            packs=[particles(a,h,u,t,32) for a,h,u,t in zip(x,z,q,scores["adaptive"])]
            queries=np.zeros((len(x),q.shape[1]*32,8))
            for i,(v,*_)in enumerate(packs):queries[i,:v.size//8]=v.reshape(-1,8)
        else:
            queries=np.broadcast_to(STATES,(len(x),len(STATES),8))
        nn=read_logits(base,ctx,torch.tensor(queries,dtype=torch.float32)).sigmoid().numpy()
        out=[]
        for i,(a,h,g,u)in enumerate(zip(x,z,r,q)):
            if small:
                v,mass,mode,_=packs[i]
                flat=v.reshape(-1,8)
                uniq,idx=np.unique(flat,axis=0,return_inverse=True)
                sparse=(local(h,g,uniq)[0]+1)/2
                utility=(.75*sparse[idx.reshape(-1)]+.25*nn[i,:len(flat)]).prod(1)
                out.append({"bounded":((mass*utility.reshape(mass.shape)).sum(1),mode)})
            else:
                values=(.75*(local(h,g,STATES)[0]+1)/2+.25*nn[i]).prod(1)
                valid=feasible(a,h,u)
                out.append({k:forecast(v[i],valid,values) for k,v in scores.items()})
        return out,flags

    def choose(self,x,z,r,q,small=False):
        records,flags=self.decide(*[np.asarray(a)[None] for a in (x,z,r,q)],small=small)
        values,states=records[0]["bounded"if small else "adaptive"]
        j=int(values.argmax())
        return dict(index=j,scores=values.tolist(),effect=states[j].astype(int).tolist(),
                    path_accepted=bool(flags[0]))

if __name__=="__main__":
    from pathlib import Path
    import sys,json
    torch.set_num_threads(1)
    data=json.loads(Path(sys.argv[1]).read_bytes())
    print(json.dumps(ExperienceMind().choose(**data,small="--bounded"in sys.argv),indent=2))
