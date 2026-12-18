"""Use a small reset budget on individual first actions. Never request a complete rollout."""
from .possible import *
from .possible_worlds import A

def options(scores,rng):
    # Four cheap experiments before commitment. Keep both exploitation
    # and disambiguation explicit, comparing to simply testing the top four.
    order=np.argsort(-scores["hybrid"].reshape(16,16).max(1))
    v=scores["linked"].reshape(16,16)
    n=scores["neural"].reshape(16,16)
    width=np.abs(v-n)+v*(1-v)
    value=scores["hybrid"].reshape(16,16)
    gain=(width*value).max(1)
    gain[order[:2]]=-1
    return dict(random=rng.permutation(16)[:4],ranked=order[:4],
                dispute=np.r_[order[:2],np.argsort(-gain)[:2]],
                neural=np.argsort(-n.max(1))[:4])

def final_stage(model,x,y,r,u,seed,both=True):
    # Hold the observed, preserved intermediate states fixed. A sampled world
    # supplies both the remaining effect and the judgment on that effect.
    rng=np.random.default_rng(seed)
    a,b,c=map(tensor,[x[None],y[None],r[None]])
    fx=form(model,a,b)
    fr=form(model,b,c)
    prediction=torch.tanh(read_logits(model,fx,tensor(u[None]))/2)
    pref=read_logits(model,fr,prediction).sigmoid()[0].numpy()
    neural=pref.prod(1)
    if not both:return neural,pref[:,1]
    w=64
    masks=alternatives(x,y,fx[0][-1].mean(-1).numpy(),rng,w,True)
    goals=alternatives(y,r,fr[0][-1].mean(-1).numpy(),rng,w,True)
    effect=Program(x,y,masks,rng)
    rate=Program(y,r,goals,rng)
    future=effect(np.broadcast_to(codes(u),(w,len(u))))
    views=rate(codes(future))>0
    return .35*neural+.65*views.all(2).mean(0),.35*pref[:,1]+.65*views[:,:,1].mean(0)

@torch.inference_mode()
def solve(model,data,seed,ask):
    x,y,r,start=data
    scores,features=propose(model,x,y,r,start,A,seed)
    candidates=options(scores,np.random.default_rng(seed))
    results={}
    for arm in ["hybrid","neural","symbolic"]:
        idx=int(scores[arm].argmax())
        results['base_'+arm]=dict(plan=idx,accepted=True)
    for name,picks in candidates.items():
        obs=np.column_stack([np.tile(start,(4,1)),A[picks]])
        mid,ratings=ask(name,picks)
        kept=np.flatnonzero(ratings[:,1]>0)
        if not len(kept):
            results[name]=dict(plan=None,accepted=False)
            continue
        tests=np.column_stack([np.repeat(mid[kept],16,0),np.tile(A,(len(kept),1))])
        new=[np.concatenate([old,extra])for old,extra in [(x,obs),(y,mid),(r,ratings)]]
        success,preserve=final_stage(model,*new,tests,seed+341,both=name!="neural")
        select=int(np.argmax(success+.12*preserve))
        pick=int(picks[kept[select//16]]*16+select%16)
        results[name]=dict(plan=pick,accepted=bool(success[select]>=.80 and preserve[select]>=.9),
            reward=float(success[select]),keep=float(preserve[select]))
    return results
