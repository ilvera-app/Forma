"""A role can query context before it becomes an obligation. No vocabulary rules at inference."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
I=D.parent
sys.path.insert(0,str(I/'assurance'))
from features import Encoder, minibatch, words, torch, nn, F

SCOPE=['clarify','shared','personal','timed']


class Context(nn.Module):
    def __init__(self,mode):
        super().__init__()
        self.mode=mode
        self.project=nn.Sequential(nn.Dropout(.12),nn.Linear(384,64),nn.GELU())
        self.mix=nn.MultiheadAttention(64,4,dropout=.12,batch_first=True)
        self.norm=nn.LayerNorm(64)
        self.queries=nn.Linear(64,4)
        self.values=nn.Sequential(nn.Dropout(.15),nn.Linear(64,4*16))
        self.output=nn.Sequential(nn.Linear(64,48),nn.GELU(),nn.Dropout(.15),nn.Linear(48,4 if mode=='flat' else 3))

    def forward(self,x,valid):
        v=self.project(x.float()*19.6)
        context=self.mix(v,v,v,key_padding_mask=~valid,need_weights=False)[0]
        u=self.norm(context+v)
        focus=self.queries(u).masked_fill(~valid[:,:,None],-torch.inf).softmax(1)
        pooled=(focus[...,None]*self.values(u).unflatten(-1,(4,16))).sum(1)
        return self.output(pooled.flatten(1))

    def loss(self,z,y):
        if self.mode=='flat':
            return F.cross_entropy(z,y)
        stage=torch.arange(3)[None,:]
        asked=(y[:,None]>=stage)
        conditional=(y[:,None]>stage).float()
        term=F.binary_cross_entropy_with_logits(z,conditional,reduction='none')
        return (term*asked).sum(1).mean()

    def probabilities(self,z):
        if self.mode=='flat':
            return z.softmax(1)
        fixed,author,stamp=z.sigmoid().unbind(1)
        return torch.stack((1-fixed, fixed*(1-author),fixed*author*(1-stamp),fixed*author*stamp),dim=1)


def pack(vectors):
    x=nn.utils.rnn.pad_sequence([v[:,1,:] for v in vectors],batch_first=True)
    mask=torch.arange(x.shape[1])[None,:]<torch.tensor([len(v) for v in vectors])[:,None]
    return x,mask


def load():
    models={}
    for name,group in torch.load(D/'context.pt',map_location='cpu',weights_only=True).items():
        models[name]=[]
        for state in group:
            net=Context(name)
            net.load_state_dict(state)
            models[name].append(net.eval())
    return models


@torch.inference_mode()
def forecast(models,x,valid):
    return {name:torch.stack([net.probabilities(net(x,valid)) for net in ensemble]).mean(0)
            for name,ensemble in models.items()}


def decide(p):
    assert torch.isfinite(p).all() and abs(p.sum().item()-1)<1e-5
    k=int(p.argmax())
    return SCOPE[k] if p[k].item()>=.8 else 'clarify'
