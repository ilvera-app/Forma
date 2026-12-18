"""Neural process learning from complete episodes. No system names, simulator calls or test feedback."""
from .endpoint_bridge import fit_bridge,Bridge
from .phase_consistency import Phase,train_phase
from .consolidate import initialize,seed_from,consolidate,Lifted
from .terminal import torch,nn

class Continuity(nn.Module):
    def __init__(self,n,s,d):
        super().__init__()
        self.direct=Lifted(n,s,d)
        self.bridge=Bridge(n,s,d)
        self.phase=Phase(n,s,d)
        self.register_buffer("weights",torch.ones(n,3)/3)
    @torch.no_grad()
    def votes(self,x,a):
        first=self.direct(x,a).sign()
        second=self.bridge(x,a)
        latent=x
        for e in a.unbind(2):
            latent=self.phase.forecast(latent,e.unsqueeze(2))
        return torch.stack([first,second,latent],-1)
    @torch.no_grad()
    def forward(self,x,a):
        return torch.where((self.votes(x,a)*self.weights[:,None,None]).sum(-1)>0,1.,-1.)
    @torch.no_grad()
    def calibrate(self,records):
        correct=[]
        for x,a,y in records:
            hit=self.votes(x,a)==y[:,:,:,None]
            correct.append(.7*hit.all(2).float().mean(1)+.3*hit.float().mean((1,2)))
        self.weights.copy_((12*torch.stack(correct).mean(0)).softmax(-1))

def direct(rule,episodes,steps=128):
    w=initialize(rule,episodes)
    torch.manual_seed(13008)
    m=seed_from(w,episodes[0][0].size(2),episodes[0][1].size(3))
    return consolidate(m,episodes,steps,lambda *args:None,8954).eval()

def learn(rule,short,long,random):
    """Fixed budget. The last 32 observations per random duration are used for calibration."""
    train=[tuple(t[:,:-32]for t in row)for row in random]
    validation=[tuple(t[:,-32:]for t in row)for row in random]
    with torch.random.fork_rng(devices=[]):
        m=Continuity(len(short[0]),short[0].size(2),short[1].size(3))
        m.direct=direct(rule,train)
        m.bridge=fit_bridge(short,long)
        m.phase=train_phase(train)
        m.calibrate(validation)
        return m.eval()
