"""One persistent neural residual. Require evidence before using a change in a new context."""
from .interaction_stream import InteractionStream,verified,accuracy,copy,torch,require
from .continual_core import F
from .adaptive_endpoint_process import AdaptiveProcess
from .pooled_endpoints import fit_process
from forma.paths import atomic
import io

class Living(InteractionStream):
    @torch.no_grad()
    def reliability(self,x,z):
        """Use only the public observations. Query outcomes cannot influence this gate."""
        require(x.size(1)==32 and z.shape[:2]==x.shape[:2],"need 32 observations")
        ctx,old=self.net.features(x[:,:24],z[:,:24],x[:,24:])
        new=old+self.net.delta(ctx,x[:,24:],old)
        y=z[:,24:]
        left,right=accuracy(old,y),accuracy(new,y)
        diff=(F.softplus(-old*y)-F.softplus(-new*y)).mean(2)
        return (~(left&~right).any(1) & ((right&~left).sum(1)>=2)
                & (diff.mean(1)>2*diff.std(1)/diff.size(1)**.5))

    @torch.no_grad()
    def effects(self,x,z,q):
        ctx,old=self.net.features(x,z,q)
        new=old+self.net.delta(ctx,q,old)
        mask=self.reliability(x,z)
        return old,new,torch.where(mask[:,None,None],new,old),mask

    @torch.no_grad()
    def decisions(self,x,z,r,q):
        old,new,live,use=self.effects(x,z,q)
        previous=self.net.base.decide(x,z,r,q)[0]
        changed=self.net.base.rate(z,r,new)
        return {"previous":previous,"direct":changed,"live":torch.where(use[:,None],changed,previous)},(old,new,live,use)

    @torch.no_grad()
    def choose(self,x,z,r,q):
        return self.decisions(x,z,r,q)[0]["live"].argmax(1)

    def advance(self,source,check):
        """No guard outcomes enter gradient training. Retain every veto in the audit history."""
        check=verified(check)
        history=self.anchors+[check]
        frozen=copy.deepcopy(self.net.delta.state_dict())
        opt=copy.deepcopy(self.optimizer.state_dict())
        bank,rng,seen=list(self.bank),self.rng.get_state(),self.seen
        def measure():
            live=[self.effects(x,z,q)[2]for x,z,q,y in history]
            loss=float(torch.stack([F.softplus(-v*t[-1]).mean()for v,t in zip(live,history)]).mean())
            return [accuracy(v,t[-1])for v,t in zip(live,history)],loss
        prior,before=measure()
        try:
            for batch in source:
                self.absorb(verified(batch))
            require(self.seen>seen and all(bool(p.isfinite().all())for p in self.net.delta.parameters()),"empty or invalid update")
            current,after=measure()
        except Exception:
            self.net.delta.load_state_dict(frozen)
            self.optimizer.load_state_dict(opt)
            self.bank,self.seen=bank,seen
            self.rng.set_state(rng)
            raise
        risk=sum(int((a&~b).sum())for a,b in zip(prior,current))
        gains=sum(int((~a&b).sum())for a,b in zip(prior,current))
        accepted=risk==0 and after<before
        if not accepted:
            self.net.delta.load_state_dict(frozen)
            self.optimizer.load_state_dict(opt)
        self.anchors=history
        entry=dict(exposures=self.seen-seen,seen=self.seen,proposed_losses=risk,
                   proposed_gains=gains,old=before,new=after,accepted=accepted)
        self.log.append(entry)
        return entry

def process_memory(path,n,random_sensor,matched_sensor):
    """Fit once, persist the measured dynamics and return the restartable predictor."""
    process,rates=fit_process(n,random_sensor,matched_sensor)
    data=io.BytesIO()
    torch.save(process.state(),data)
    atomic(path,data.getvalue())
    return AdaptiveProcess.restore(torch.load(path,weights_only=True,map_location="cpu")),rates
