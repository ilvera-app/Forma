"""Consolidate a fast prediction by replaying only the observed endpoints."""
from .latent_transition import Lifted
from .experience import torch,F,evolve

def initialize(rule,episodes):
    # The update learned on 32 records expects sums of gradients scaled by sqrt(32).
    # Larger contexts enter as balanced chunks of the same size, averaged in parameter space.
    size=sum(x.size(1)for x,_,_ in episodes)
    parts=size//32
    if not parts or size%32 or any(x.size(1)%parts for x,_,_ in episodes):
        raise ValueError("use batches of 32 episodes balanced across durations")
    batch=episodes[0][0].size(0)
    with torch.no_grad():
        grouped=[tuple(z.reshape(batch*parts,-1,*z.shape[2:])for z in row)for row in episodes]
        weights=rule.adapt(grouped)
        return weights.reshape(batch,parts,*weights.shape[1:]).mean(1)
def seed_from(w,s,d):
    net=Lifted(len(w),s,d)
    with torch.no_grad():
        net.memory.zero_()
        net.mix.w.copy_(w[:,1:])
        net.mix.b.copy_(w[:,:1])
        net.out.w.mul_(.15)
    return net

def consolidate(net,episodes,steps,checkpoint,seed):
    rng=torch.Generator().manual_seed(seed)
    opt=torch.optim.AdamW(net.parameters(),lr=.025)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,steps,eta_min=.001)
    for j in range(steps):
        x,a,y=episodes[j%len(episodes)]
        n=min(48,x.size(1))
        ids=torch.randperm(x.size(1),generator=rng)[:n]
        loss=F.softplus(-net(x[:,ids],a[:,ids])*y[:,ids]).mean((1,2)).sum()
        # L1 prior on the same pairwise connections as the historical sparse control.
        loss=loss+net.mix.w.abs().sum()*.0025+net.out.w.abs().sum()*.003+net.bias.w.square().sum()*.0005
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
        if j+1 in (32,128,steps):checkpoint(j+1,net)
    return net.eval()
