"""Neural decision updates supported by context-specific coordinate equations."""
import torch
from torch import nn
import torch.nn.functional as F
from .latent_coordinates import discover,interval
from .coordinate_network import Reader
from .latent_judge import Judge
from .reliability import Partner
from forma.paths import require

def validate(x,z,r,q):
    b=len(x)
    require(b>0 and x.shape==(b,32,12) and z.shape==(b,32,8) and r.shape==(b,32,2)
            and q.shape==(b,8,12),"decision packet")
    require(all(t.device.type=="cpu" and bool((t.abs()==1).all())for t in (x,z,r,q)),"signed CPU observations")
    require(not (x[:,:,None]==q[:,None]).all(3).any(),"query exposed")

class Coordinates(nn.Module):
    def __init__(self,prior=None,reader=None,judge=None):
        super().__init__()
        self.prior=prior if prior is not None else Partner()
        self.reader=reader if reader is not None else Reader()
        self.judge=judge if judge is not None else Judge()

    @staticmethod
    def guard(old,votes,proven,positive=2.5,negative=2.):
        # The proposed and displaced choices both need supported effects.
        # Both judgment networks must give the same direction with margin.
        joint=F.logsigmoid(votes).sum(2).mean(-1)
        good=(votes>positive).all((2,3))&proven
        bad=(votes< -negative).all(3).any(2)&proven
        target=joint.masked_fill(~good,-torch.inf).argmax(1)
        change=good.any(1)&bad.gather(1,old[:,None]).flatten()
        return torch.where(change,target,old)

    def evaluate_code(self,old,base,code,y,r,*,diagnostics=False):
        exact=interval(code,y)
        pred=self.reader(code,y,base)
        signs=torch.where(pred>0,1.,-1.)
        agree=(signs==exact).all(-1)
        feedback=self.judge.predict(y,r,signs)
        previous=self.prior.goals.predict(y,r,r,signs)
        votes=torch.stack([feedback,previous],-1)
        chosen=self.guard(old,votes,agree)
        result={"live":chosen}
        if diagnostics:
            raw=F.logsigmoid(votes).sum(2).mean(-1).argmax(1)
            result["unguarded"]=raw
            # The analytic control sees the same equations with the frozen goal reader only.
            certain=exact.ne(0).all(-1)
            value=self.prior.goals.predict(y,r,r,exact)
            result["analytic"]=self.guard(old,value.unsqueeze(-1),certain)
            result["reader_only"]=self.guard(old,previous.unsqueeze(-1),agree)
            result["relaxed"]=self.guard(old,votes,agree,0.,0.)
        return result,signs,agree

    @torch.no_grad()
    def policy(self,x,z,r,q,*,diagnostics=False):
        validate(x,z,r,q)
        info,v,p=self.prior.measures(x,z,r,q)
        base=v[:,:,:,1]
        old=(self.prior.select(info)[:,None]*p).sum(2).argmax(1)
        code=discover(x,z,q)
        result,signs,agree=self.evaluate_code(old,base,code,z,r,diagnostics=diagnostics)
        result["previous"]=old
        if diagnostics:
            for depth in (0,1):
                shallow=discover(x,z,q,depth)
                arm=self.evaluate_code(old,base,shallow,z,r)[0]
                result["depth"+str(depth)]=arm["live"]
        return result,signs,agree,code

    @torch.no_grad()
    def choose(self,x,z,r,q):
        return self.policy(x,z,r,q)[0]["live"]
