"""Build a concept once. Learn reliability by hiding rows inside the visible evidence."""
from .cache_fit import restore,CachedWorld
from .concept_agent import tensor
import torch,numpy as np

def form(m,x,y):
    # One shared conditional network models all output channels.
    b,n,d=x.shape
    k=y.shape[-1]
    ctx=m.form(tensor(x).repeat_interleave(k,0),tensor(y).transpose(1,2).reshape(-1,n))
    return ctx,k

def read_logits(m,ctx,q):
    b,t,d=q.shape
    h,k=ctx
    logits=m.read(h,tensor(q).repeat_interleave(k,0))
    return logits.reshape(b,k,t).transpose(1,2).contiguous()
def p(m,x,y,q):
    return read_logits(m,form(m,x,y),q).sigmoid().numpy()
def cross(m,x,y,r):
    n=x.shape[1]
    chunks=[]
    for j in range(4):
        mask=np.arange(n)%4==j
        z=read_logits(m,form(m,x[:,~mask],y[:,~mask]),x[:,mask])
        end=read_logits(m,form(m,y[:,~mask],r[:,~mask]),torch.tanh(z*.5))
        direct=read_logits(m,form(m,x[:,~mask],r[:,~mask]),x[:,mask])
        chunks.append((z,end,direct,tensor(y[:,mask]),tensor(r[:,mask])))
    return [torch.cat(a,1)for a in zip(*chunks)]

def calibrate(z,y):
    # Independent episodes; no test decisions or query outcomes enter this fit.
    grid=torch.linspace(0,1.5,31)
    cost=torch.nn.functional.softplus(-z[...,None]*y[...,None]*grid).mean((1,2))
    return grid[cost.argmin(1)][:,None,None]

@torch.inference_mode()
def plan(m,x,y,r,q):
    z,e,d,truth,goals=cross(m,x,y,r)
    beta=calibrate(z,truth)
    seq=calibrate(e,goals)
    direct=calibrate(d,goals)
    belief=read_logits(m,form(m,x,y),q)
    intent=read_logits(m,form(m,y,r),torch.tanh(belief*.5))
    shortcut=read_logits(m,form(m,x,r),q)
    # Convex mixture selected from cross-predictions of visible outcomes.
    alpha=torch.linspace(0,1,11)
    combo=(e*seq)[...,None]*alpha+(d*direct)[...,None]*(1-alpha)
    losses=torch.nn.functional.softplus(-goals[...,None]*combo).mean((1,2))
    mix=alpha[losses.argmin(1)][:,None,None]
    final=(mix*intent*seq+(1-mix)*shortcut*direct).sigmoid()
    def choose(probs):
        joint=probs.prod(-1)
        return torch.stack([joint.argmax(1).float(),joint.amax(1)],1).tolist()
    return dict(raw=choose(intent.sigmoid()),direct=choose(shortcut.sigmoid()),calibrated=choose(final),
        state=belief.sigmoid().numpy(),intent=final.numpy(),reliability=beta.flatten().tolist(),
        alpha=mix.flatten().tolist(),evidence=((z*truth)>0).float().mean((1,2)).tolist())
