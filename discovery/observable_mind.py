"""Opt-in decision API for a deterministic, observable binary world.
Use only when the caller can evaluate nearby states safely in a resettable copy."""
from .active_sensing import explore
from .inductive_revision import PartialMind
from .sensing import pack,np,require

class ObservableMind:
    def __init__(self):
        self.base=PartialMind()
    def choose(self,x,z,r,q,*,observe=None,budget=0):
        """observe accepts a batch of signed inputs and returns only their eight effect channels.
        A missing sensor or zero budget runs the frozen fixed-information policy."""
        require(budget in (0,96,192,384),"budget must be 0, 96, 192 or 384")
        x,z,r,q=(np.array(t,copy=True)for t in (x,z,r,q))
        require([v.shape for v in (x,z,r,q)]==[(32,12),(32,8),(32,2),(8,12)],"shape")
        require(all(np.isin(v,[-1,1]).all()for v in [x,z,r,q]),"signed inputs")
        blocked=set(pack(np.vstack([x,q])))
        require(len(blocked)==40,"duplicate observations or candidates")
        outcome=self.base.batch(x[None],z[None],r[None],q[None])[0][0]["decision"]
        previous,_,scores=outcome
        proposed=previous
        probes=[]
        def ask(rows):
            ids=set(pack(rows))
            require(not ids&blocked and len(ids)==len(rows)and len(probes)+len(ids)<=budget,"unauthorized probe")
            blocked.update(ids)
            y=np.asarray(observe(rows.copy()))
            require(y.shape==(len(rows),8) and np.isin(y,[-1,1]).all(),"effect-only response required")
            probes.extend(int(t)for t in pack(rows))
            return y
        if budget and observe is not None:
            proposed,n=explore(x,z,r,q,scores,ask,limit=budget)
            require(n==len(probes),"probe accounting")
        return dict(index=int(proposed),prior=int(previous),changed=bool(previous!=proposed),probes=len(probes),inputs=probes)
