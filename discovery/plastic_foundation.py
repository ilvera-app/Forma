"""Replay and output-layer margin repair for continuous endpoint learning."""
from .continual_core import Stream,accuracy,combine,torch,F,copy,require

class Plastic(Stream):
    def __init__(self,seed=8237):
        super().__init__(seed)
        self.optimizer=torch.optim.AdamW(self.net.delta.parameters(),lr=.002)

    @torch.no_grad()
    def repair(self,anchors,previous):
        # The final neural correction is bounded with 5*tanh(v/5).
        # For a previously correct bit, keeping its sign is a halfspace in v.
        last=self.net.delta.readout[-1]
        rows=[]
        bounds=[]
        for (x,z,q,y),old in zip(anchors,previous,strict=True):
            ctx,base=self.net.features(x,z,q)
            features=[]
            hook=last.register_forward_pre_hook(lambda module,args:features.append(args[0]))
            try:self.net.delta(ctx,q,base)
            finally:hook.remove()
            keep=accuracy(old,y)[:,:,None]&(y*base<5)
            if not keep.any():continue
            val=features[0][keep]
            a=torch.cat([val,torch.ones_like(val[:,:1])],1)*y[keep][:,None]
            b=5*torch.atanh((-y[keep]*base[keep]/5).clamp(-.999999,.999999))
            rows.append(a)
            bounds.append(b+.002)
        if not rows:return
        a,b=torch.cat(rows),torch.cat(bounds)
        norm=a.square().sum(1).clamp(min=1e-8)
        v=torch.cat([last.weight.flatten(),last.bias])
        # Cyclic orthogonal projection. Validate actual predictions after the update.
        for _ in range(24):
            wrong=(a@v<b).nonzero().flatten()
            if not len(wrong):break
            for i in wrong:
                v+=a[i]*((b[i]-a[i]@v)/norm[i]).clamp(min=0)
        last.weight.copy_(v[:-1][None])
        last.bias.copy_(v[-1:])

    def advance(self,source,check):
        check=tuple(torch.as_tensor(v,dtype=torch.float32,device="cpu").detach().clone()for v in check)
        history=self.anchors+[check]
        snapshot=copy.deepcopy(self.net.delta.state_dict())
        optimizer=copy.deepcopy(self.optimizer.state_dict())
        count=self.seen
        @torch.no_grad()
        def measure():return [self.net(x,z,q)for x,z,q,y in history]
        previous=measure()
        lost=lambda current:sum(int((accuracy(a,t[-1])&~accuracy(b,t[-1])).sum())for a,b,t in zip(previous,current,history))
        def error(values):
            return float(torch.stack([F.softplus(-v*t[-1]).mean()for v,t in zip(values,history)]).mean())
        try:
            for j,batch in enumerate(source):
                # Mix the arriving evidence with a sample from older environments.
                x,z,q,y=[torch.as_tensor(t,dtype=torch.float32,device="cpu").detach().clone()for t in batch]
                require(x.ndim==3 and x.shape[:2]==z.shape[:2]and q.shape[:2]==y.shape[:2]
                     and x.size(0)==q.size(0)and x.size(2)==q.size(2)and z.size(2)==y.size(2)
                     and all(bool((t.abs()==1).all())for t in (x,z,q,y)),"verified binary outcomes required")
                row=x,z,q,y
                self.seen+=len(x)
                pool=[v for v in self.bank if all(l.shape[1:]==r.shape[1:]for l,r in zip(row,v))]
                if pool:
                    replay=pool[int(self.select(len(pool),1)[0])]
                    x,z,q,y=combine([row,replay])
                loss=F.softplus(-self.net(x,z,q)*y).mean()
                if j%4==0:
                    ids=int(self.select(len(history),1)[0])
                    tx,tz,tq,ty=history[ids]
                    keep=accuracy(previous[ids],ty)
                    if keep.any():
                        margin=self.net(tx,tz,tq)[keep]*ty[keep]
                        loss=loss+2*(.15-margin).relu().square().mean()
                self.optimizer.zero_grad()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.net.delta.parameters(),1.)
                self.optimizer.step()
                if len(self.bank)<64:self.bank.append(row)
                else:
                    pos=int(torch.randint(max(64,self.seen//len(row[0])),(1,),generator=self.rng))
                    if pos<64:self.bank[pos]=row
            proposed=measure()
            risk=lost(proposed)
            if risk:self.repair(history,previous)
            final=measure()
            before,after=error(previous),error(final)
            misses=lost(final)
            admit=misses==0 and after<before
        except Exception:
            self.net.delta.load_state_dict(snapshot)
            self.optimizer.load_state_dict(optimizer)
            raise
        if not admit:
            self.net.delta.load_state_dict(snapshot)
            self.optimizer.load_state_dict(optimizer)
        self.anchors=history
        entry=dict(exposures=self.seen-count,seen=self.seen,proposed_losses=risk,remaining=misses,
                old=before,new=after,accepted=admit)
        self.log.append(entry)
        return entry
