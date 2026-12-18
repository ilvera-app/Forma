"""Active effect-based search. No task IDs or evaluator in this module."""
from .consequence_space import *
from .joint_python import patch
from .structural_growth import features as structural

def solve(model,source,baseline,options,execute,budget=40,active=True,combine=True):
    bits,lines=baseline
    required={i for i,v in enumerate(bits)if not v}
    if not required or not options:return dict(choice=[],log=[]),None
    x=structural(source,baseline,options) if model.w.shape[0]!=159 else describe(source,baseline,options)
    prior=model.rank(x)
    score=prior.copy()
    records=[]
    paid=[]
    y=[]
    partial={}
    pairs=[]
    seen=set()
    proposals=[]
    byline=np.array([e["line"]for e in options])
    available=np.ones(len(options),bool)
    # A missing failing assertion cannot be explained solely by an unexecuted line.
    # Filtering is a preference, since traces may be incomplete.
    if lines:
        for i in required:
            if i<len(lines)and lines[i]:score-=.08*~np.isin(byline,lines[i])
    initial=score.copy()
    while len(records)<budget and (available.any()or pairs):
        if pairs:
            _,i,j=max(pairs)
            pairs.remove((_,i,j))
            ids=[i,j]
        else:
            idx=int(np.where(available,score,-np.inf).argmax())
            ids=[idx]
            available[idx]=False
        result=execute(ids)
        r,done=result or ([],False)
        reward=targets(bits,result)
        fixed={i for i in required if i<len(r)and r[i]}
        ok=bool(reward[2])
        records.append(dict(ids=ids,restored=len(fixed),regress=reward[1],ok=ok))
        if len(ids)==1:
            paid.append(idx)
            y.append(reward)
            if active:
                # Downweight sampled regions with no effect, prioritize alternate
                # interventions near a partially restored behavior.
                same=byline==byline[idx]
                score+=same*(.06*reward[0]-.035*reward[1]-.018*(not fixed))
                score-=.007*np.array([e["op"]==options[idx]["op"]for e in options])
            if combine and done and fixed and not ok and reward[1]==0:
                for j,other in partial.items():
                    a,b=options[idx],options[j]
                    if (a["hi"]<=b["lo"]or b["hi"]<=a["lo"])and other-fixed and fixed-other:
                        pairs.append((len(fixed|other),j,idx))
                partial[idx]=fixed
        if ok:
            # One selected solution. Avoid caching test-specific answers.
            proposals=ids
            break
    return dict(choice=proposals,log=records),(x[paid],np.array(y)) if paid else None

def learn(model,batches,protect=True):
    for x,y in batches:model.observe(x,y)
    model.consolidate(protect)
    if protect:
        for x,y in batches:model.protect(x,y)
