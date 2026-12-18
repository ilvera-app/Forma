"""CPU joint model. Language and code enter as features. Solver actions are typed programs."""
from __future__ import annotations
import math
import numpy as np
import torch
from torch import nn
from torch.nn import functional as F
from .horizon_sense import LABELS,LABEL_FAMILY,TOKEN_COUNT
from .horizon_features import OPS
from .paths import key,require

SCHEMA="horizon.1"
SIZE=128
FEATURES=221
PROPOSAL=len(OPS)+9


class Transform(nn.Module):
    def __init__(self,width=SIZE):
        super().__init__()
        self.net=nn.Sequential(nn.LayerNorm(width),nn.Linear(width,width*2),nn.GELU(),
                               nn.Dropout(.13),nn.Linear(width*2,width))

    def forward(self,x):return x+.45*self.net(x)


class Horizon(nn.Module):
    def __init__(self):
        super().__init__()
        self.words=nn.EmbeddingBag(TOKEN_COUNT,SIZE,mode="sum",padding_idx=0,sparse=True)
        nn.init.normal_(self.words.weight,std=.07)
        with torch.no_grad():self.words.weight[0].zero_()
        self.stem=nn.LayerNorm(SIZE)
        self.shared=Transform()
        self.language=Transform()
        self.program=Transform()
        self.align=nn.Sequential(nn.LayerNorm(SIZE),nn.Linear(SIZE,SIZE,bias=False))
        self.source=nn.Sequential(nn.LayerNorm(2*SIZE),nn.Linear(SIZE*2,SIZE),nn.GELU(),Transform())
        self.action=nn.Linear(SIZE,len(LABELS))
        self.measurement=nn.Sequential(nn.Linear(FEATURES,SIZE),nn.LayerNorm(SIZE),nn.GELU(),Transform())
        self.plan=nn.Linear(SIZE,len(OPS))
        self.assess=nn.Sequential(nn.Linear(SIZE+PROPOSAL,SIZE),nn.LayerNorm(SIZE),nn.GELU(),nn.Dropout(.12),
                                  nn.Linear(SIZE,48),nn.GELU(),nn.Linear(48,1))
        self.log_temperature=nn.Parameter(torch.tensor(math.log(14.)))
        self.register_buffer("center",torch.zeros(FEATURES))
        self.register_buffer("spread",torch.ones(FEATURES))
        mask=torch.zeros(len(LABELS),len(LABELS),dtype=torch.bool)
        for i,(tag,_)in enumerate(LABELS):mask[i,LABEL_FAMILY[tag]]=True
        self.register_buffer("family",mask)
        self.register_buffer("frequency",torch.ones(TOKEN_COUNT))
        self.register_buffer("schema",torch.tensor(list(bytes.fromhex(key([SCHEMA,OPS,LABELS]))),dtype=torch.uint8))

    def pool(self,x,drop=0.):
        if self.training and drop:
            x=x.masked_fill(torch.rand(x.shape,device=x.device)<drop,0)
        return self.stem(self.words(x,per_sample_weights=self.frequency[x]))

    def embed(self,x,text=True,drop=0.):
        z=self.shared(self.pool(x,drop))
        return F.normalize(self.align((self.language if text else self.program)(z)),dim=-1)

    def sites(self,tokens,hints,drop=0.):
        a=self.shared(self.pool(tokens,drop))
        b=self.language(self.pool(hints,drop*2))
        if self.training:b=b*(torch.rand(len(b),1,device=b.device)>.2)
        return self.action(self.source(torch.cat([a,b],-1)))

    def relation(self,x):
        return self.shared(self.measurement(((x-self.center)*self.spread).clamp(-5,5)))

    def survival(self,signal,candidates):
        return self.assess(torch.cat([signal,candidates],dim=-1)).squeeze(-1)


def save_weights(path,model):
    import io
    from .paths import atomic
    buf=io.BytesIO()
    np.savez(buf,**{k:v.detach().cpu().numpy()for k,v in model.state_dict().items()})
    atomic(path,buf.getvalue())


def load_weights(path):
    model=Horizon()
    with np.load(path,allow_pickle=False) as data:
        weights={k:torch.from_numpy(v)for k,v in data.items()}
    require(torch.equal(weights["schema"],model.schema) and all(torch.isfinite(v).all().item()for v in weights.values()),
            "Incompatible or nonfinite model")
    model.load_state_dict(weights,strict=True)
    return model.eval()
