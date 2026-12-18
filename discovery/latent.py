"""Find a lower-dimensional intervention language where observed partitions are simple."""
import numpy as np
from .mechanism import *

PARITY=SIZE[MASKS]&1

def basis(obs):
    # A parity is an observed candidate dimension when it is constant within
    # every observed class and still distinguishes at least two classes.
    masks=np.array(list(obs),dtype=np.int16)
    signatures=partitions(columns(obs))
    v=PARITY[:,masks]
    votes=np.zeros(U)
    for labels,parts in signatures.items():
        labels=np.array(labels)
        count=labels.max()+1
        if count>len(masks)//2:continue
        first=np.unique(labels,return_index=True)[1]
        ok=np.all(v==v[:,first[labels]],axis=1)
        options=np.flatnonzero(ok)
        if len(options)<2:continue
        votes[options]+=math.sqrt(len(parts))/((len(options)-1)*math.log2(count))
    votes[0]=0
    span={0}
    chosen=[]
    for a in sorted(range(1,U),key=lambda a:(-votes[a],a.bit_count(),a)):
        if a in span:continue
        if not votes[a]and a.bit_count()>1:continue
        chosen.append(a)
        span.update([v^a for v in span])
        if len(chosen)==N:break
    assert len(chosen)==N
    return chosen


def coords(chosen):
    z=(PARITY[chosen].T@np.array(BITS,dtype=int)).astype(np.int16)
    assert len(np.unique(z))==U
    return z


def induce(obs,adaptive=True):
    axes=basis(obs)if adaptive else BITS
    trans=coords(axes)
    alt={int(trans[i]):v for i,v in obs.items()}
    model,missing,doubt=learn(alt)
    model["axes"]=axes
    return model,missing[trans],doubt[trans]


def render(model):
    raw=simulate(model)
    return [raw[x]for x in coords(model["axes"])]


def emit(model):
    """Emit a standalone Python simulator without the original implementation or observations."""
    terms=[]
    for rule in model["rules"]:
        mask=rule["mask"]
        values,_=forecast(mask,rule["observed"])
        proj={int(x):int(values[x])for x in np.unique(IDS&mask)}
        terms.append((mask,proj,rule["positions"]))
    return "\n".join(["def predict(flags):",
         "    state = sum(((flags & axis).bit_count() & 1) << j for j,axis in enumerate("+repr(model["axes"])+"))",
         "    out = "+repr(model["reference"]),
         "    for mask, mapping, parts in "+repr(terms)+":",
         "        symbol = mapping[state & mask]",
         "        for offset,alphabet in parts:",
         "            out[offset] = alphabet[symbol]",
         "    return ''.join(out)",""])


def active(obs,available,prior,adaptive):
    prog,missing,doubt=induce(obs,adaptive)
    z=coords(prog["axes"])
    # Estimate which possible experiment will discharge a missing table entry
    # or distinguish competing mechanisms, then combine with prior risk.
    pairs=COINCIDE[list(obs)].sum(axis=0)
    coverage=COINCIDE@(prior/(1+pairs)**1.8)
    distance=DIST[:,list(obs)].min(axis=1)
    scores=(coverage/max(.01,float(coverage.max()))+.10*distance+
            1.4*doubt/max(1,float(doubt.max()))+1.6*missing/max(1,float(missing.max())))
    if not np.array_equal(z,IDS):
        counts=COINCIDE[z[list(obs)]].sum(axis=0)
        novelty=COINCIDE[z]@(1/(counts+1))
        scores+=novelty/max(1,novelty.max())
    return max(available,key=lambda a:scores[a]),prog


def process(query,available,method,budget,transfer=None):
    obs={x:query(x)for x in FIRST}
    prior=np.ones(len(PAIRS))
    if transfer is not None:prior=.04+transfer.predict_proba(factors(obs))[:,1]
    pool=list(available)
    log=[]
    adaptive=method!="fixed_axes"
    while len(obs)<budget:
        if method in ("uniform","coverage"):
            x=experiment(obs,pool,method)
            prog=induce(obs,adaptive)[0]
        else:
            x,prog=active(obs,pool,prior,adaptive)
        before=render(prog)[x]
        truth=query(x)
        pool.remove(x)
        log.append(dict(x=int(x),surprise=before!=truth,axes=prog["axes"],forecast=before))
        obs[x]=truth
        if transfer is not None:disagreement(before,truth,x,prior)
    return obs,log,induce(obs,adaptive)[0]
