"""Protect exact measured outcomes by constraining neural learning, before a veto is needed."""
from .living_foundation import Living,torch,F,accuracy,copy,verified,require

class Projected(Living):
    """Learn a representation then constrain the shared readout in that representation."""
    def _freeze(self):
        self.net.delta.requires_grad_(False)
        self.net.delta.readout[-1].requires_grad_(True)

    @torch.no_grad()
    def constraints(self,history,values):
        # If the frozen logit is l and desired sign is y then
        # y*(l+5*tanh((a.w)/5))>0 iff (y*a).w>5*atanh(-y*l/5).
        last=self.net.delta.readout[-1]
        rows=[]
        rhs=[]
        for (x,z,q,y),old in zip(history,values,strict=True):
            if not accuracy(old,y).any():continue
            ctx,base=self.net.features(x,z,q)
            keep=accuracy(old,y)[...,None] & (y*base<5)
            if not keep.any():continue
            h=[]
            hook=last.register_forward_pre_hook(lambda module,args:h.append(args[0]))
            try:self.net.delta(ctx,q,base)
            finally:hook.remove()
            a=h[0][keep]
            a=torch.cat([a,torch.ones_like(a[:,:1])],1)*y[keep][:,None]
            b=5*torch.atanh((-base[keep]*y[keep]/5).clamp(-.9999999,.9999999))
            rows.append(a)
            rhs.append(b)
        if not rows:return None
        a,b=torch.cat(rows),torch.cat(rhs)
        norm=a.norm(dim=1).clamp(min=1e-8)
        return a/norm[:,None],b/norm

    @torch.no_grad()
    def project(self,bounds,origin):
        if bounds is None:return
        a,b=bounds
        last=self.net.delta.readout[-1]
        v=torch.cat([last.weight.flatten(),last.bias])
        target=b+(a@origin-b).clamp(min=0,max=.006)*.5
        for _ in range(32):
            wrong=(a@v<target).nonzero().flatten()
            if not len(wrong):break
            for i in wrong:v+=a[i]*(target[i]-a[i]@v).clamp(min=0)
        # One analytic feasible step for all remaining tight margins.
        drift=a@(origin-v)
        if (drift>0).any():
            fraction=((a@origin-b).clamp_min(0)/drift.clamp_min(1e-12))[drift>0].amin()
            if fraction<1:v=origin+.97*fraction*(v-origin)
        last.weight.copy_(v[None,:-1])
        last.bias.copy_(v[-1:])

    def advance(self,source,check):
        check=verified(check)
        hist=self.anchors+[check]
        trained=any(v["accepted"] for v in self.log)
        if trained:self._freeze()
        last=self.net.delta.readout[-1]
        start=torch.cat([last.weight.detach().flatten(),last.bias.detach()])
        saved=copy.deepcopy(self.net.delta.state_dict())
        opt=copy.deepcopy(self.optimizer.state_dict())
        bank,rng,seen=list(self.bank),self.rng.get_state(),self.seen
        @torch.no_grad()
        def measure():
            raw=[self.net(x,z,q)for x,z,q,y in hist]
            deployed=[self.effects(x,z,q)[2]for x,z,q,y in hist]
            return raw,deployed
        def losses(old,new):
            return sum(int((accuracy(a,t[-1])&~accuracy(b,t[-1])).sum())for a,b,t in zip(old,new,hist))
        def error(values):
            return float(torch.stack([F.softplus(-v*t[-1]).mean()for v,t in zip(values,hist)]).mean())
        old,previous=measure()
        constraints=self.constraints(hist,old)if trained else None
        try:
            for i,row in enumerate(source):
                self.absorb(verified(row))
                if trained and i%10==9:self.project(constraints,start)
            require(self.seen>seen and all(bool(p.isfinite().all())for p in self.net.delta.parameters()),"invalid stream")
            if trained:self.project(constraints,start)
            else:super().repair(hist,old)
            raw,live=measure()
        except Exception:
            self.net.delta.load_state_dict(saved)
            self.optimizer.load_state_dict(opt)
            self.bank,self.seen=bank,seen
            self.rng.set_state(rng)
            raise
        a,b=error(old),error(raw)
        risk=losses(old,raw)
        misses=losses(previous,live)
        accept=risk==misses==0 and b<a
        if not accept:
            self.net.delta.load_state_dict(saved)
            self.optimizer.load_state_dict(opt)
        self.anchors=hist
        entry=dict(exposures=self.seen-seen,seen=self.seen,proposed_losses=risk,live_losses=misses,
                proposed_gains=losses(raw,old),old=a,new=b,accepted=accept)
        self.log.append(entry)
        return entry
