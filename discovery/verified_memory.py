"""Stable action interface for the continually trained neural predictor."""
from .projected_stream import Projected,torch,require

class VerifiedMemory(Projected):
    @torch.no_grad()
    def decisions(self,x,z,r,q):
        require(x.ndim==3 and x.size(1)==32 and z.shape[:2]==r.shape[:2]==x.shape[:2] and
                q.size(0)==x.size(0) and q.size(2)==x.size(2),"inconsistent decision packet")
        require(all(bool((v.abs()==1).all())for v in (x,z,r,q)),"signed observations")
        require(not (x[:,:,None]==q[:,None]).all(3).any(),"query already in observations")
        # A more accurate effect model does not make the goal reader more reliable.
        # Keep the original learned trust in that reader even on well-evidenced effects.
        arms=self.net.compare(x,z,r,q,{"adjusted":self.net.delta})
        evidence=self.effects(x,z,q)
        use=evidence[-1]
        arms["live"]=torch.where(use[:,None],arms["adjusted"],arms["previous"])
        return arms,evidence
