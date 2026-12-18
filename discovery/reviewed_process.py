"""Frozen neural predictor for reviewed binary traces. No evaluator or search."""
from .consequence_gate import Coupled,Metric,Gate,Forecast,torch
from .consequence_rollout import Process
from forma.paths import STATE,HOME,read,sha,require

def checkpoint(name,n,cls):
    f=STATE/f"intent-field/{name}/{n}.pt"
    require(sha(f)==read(HOME/f"results/intent-field/{name}/{n}.json")["sha"],"changed weights")
    m=cls()
    m.load_state_dict(torch.load(f,map_location="cpu",weights_only=True))
    return m.eval()

class ReviewedProcess:
    def __init__(self):
        self.metric=checkpoint("metric",3000,Metric)
        self.coupled=checkpoint("coupled",2400,Coupled)
        self.gate=checkpoint("gate",500,Gate)
    @torch.inference_mode()
    def predict(self,before,events,after,approve,start,future,preferences=None):
        """One process. Observations [N,S], [N,E], [N,S], review [N] in {0,1}.
        Queries [Q,S], [Q,T,E]. Optional preferences ([M,S],[M]) use signed labels."""
        def signed(a,rank):
            v=torch.as_tensor(a,dtype=torch.float32,device="cpu")
            require(v.ndim==rank and min(v.shape)>0 and (v.abs()==1).all().item(),"signed binary data")
            return v
        x,e,y,q,t=(signed(a,r)for a,r in zip((before,events,after,start,future),(2,2,2,2,3)))
        keep=torch.as_tensor(approve,device="cpu")
        require(keep.shape==(len(x),)and ((keep==0)|(keep==1)).all().item(),"review flags")
        require(x.shape==y.shape and len(e)==len(x)and q.size(1)==x.size(1)
                and t.size(2)==e.size(1)and len(q)==len(t),"inconsistent shapes")
        if keep.sum()<4:return dict(status="insufficient reviewed transitions",states=None)
        a,b,c=(v[keep.bool()][None]for v in (x,e,y))
        # Scope the reliability summary to an immutable context, never another request.
        net=Forecast(self.metric,self.coupled,self.gate)
        z=q[None]
        states=[]
        for event in t.unbind(1):
            v=net.predict(torch.cat([a,b],-1),c,c,torch.cat([z,event[None]],-1))
            z=torch.where(v>0,1.,-1.)
            states.append(z[0])
        predicted=torch.stack(states,1)
        result=dict(status="estimated",states=predicted,approval_logits=None)
        if preferences is not None:
            obs,label=preferences
            obs=signed(obs,2)
            label=signed(label,1)
            require(obs.shape==(len(label),x.size(1)),"preference shape")
            result["approval_logits"]=self.metric(obs[None],torch.zeros_like(label[None]),label[None],
                predicted.flatten(0,1)[None]).view(len(q),-1)
        return result
