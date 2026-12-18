"""Budgeted, effect-only counterfactual observation. Fallback to the original policy."""
from .sensing import pack,unpack,interpolate,local,STATES,require,np,itertools
def decision(values,q,x,z,base):
    estimate=interpolate(x,z,q)
    e=(np.arctanh(np.clip(estimate,-.995,.995))*2.)@STATES.T
    weights=np.exp(e-e.max(1,keepdims=True))
    forecast=weights@values/weights.sum(1)
    strength=np.abs(estimate).mean(1)
    mix=strength*(1-np.clip(np.ptp(base),0,1))
    score=base+(forecast-base)*mix
    return score,strength,forecast
def advantage(scores):
    ordered=np.sort(scores)
    return ordered[-1]-ordered[-2]
def explore(x,z,r,q,base,ask,random=False,limit=384):
    p=np.asarray(base)
    if advantage(p)>=.75:
        return int(p.argmax()),0
    values=((1+local(z,r,STATES)[0])*.5).prod(1)
    forbidden=set(pack(np.vstack([x,q])))
    ids=pack(q)
    rng=np.random.default_rng(11641)
    candidates=rng.permutation(4096)
    pairs=np.array([(1<<i)+(1<<j)for i,j in itertools.combinations(range(x.shape[1]),2)])
    count=0
    current=p
    strength=np.ones(len(q))
    forecast=p
    for level in [96,192,384]:
        if level>limit:break
        if random:pool=candidates
        elif not count:pool=(ids[:,None]^(1<<np.arange(x.shape[1]))).ravel()
        else:
            # Priority for ambiguous or contested hypotheses. Preserve coverage
            # across all options with a round-robin floor.
            importance=.25+np.maximum(current,forecast)+np.abs(p-forecast)+(1-strength)
            blocks=ids[:,None]^rng.permutation(pairs)
            order=(np.arange(len(pairs))[None,:]+.5)/importance[:,None]
            pool=blocks.ravel()[np.argsort(order.ravel(),kind="stable")]
        more=list(dict.fromkeys(int(a)for a in pool if a not in forbidden))[:level-count]
        if len(more)<level-count:
            used=set(more)|forbidden
            more.extend([int(v)for v in candidates if v not in used][:level-count-len(more)])
        tests=unpack(more)
        obs=ask(tests)
        forbidden.update(more)
        x=np.vstack([x,tests])
        z=np.vstack([z,obs])
        prev=current
        current,strength,forecast=decision(values,q,x,z,p)
        count=level
        if advantage(current)>=.36 and current.argmax()==prev.argmax():break
    return int(current.argmax()),count
