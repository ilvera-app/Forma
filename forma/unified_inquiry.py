"""A common disagreement-driven evidence loop over the frozen mixed program learner."""
import math
from collections import Counter
import numpy as np
from . import unified_search as u,unified_rank as rank
from .paths import canonical,key,require

def derive(agent,rows):
    data=sorted(rows,key=canonical)
    knowledge,freq=agent.bank.consult(data)
    terms,stats=u.search(data,knowledge)
    if not terms:return [],stats
    x=rank.describe(data,terms,stats,knowledge[1],freq)
    scores=agent.model.predict_proba(x)[:,1]
    return sorted(zip(terms,map(float,scores)),key=lambda t:-t[1]),stats

def query(hypotheses,inputs,remaining):
    def information(j):
        buckets=Counter()
        for term,s in hypotheses:
            v=u.eval_term(term,inputs[j])
            buckets[u.atom(v)]+=max(.04,s)**1.5
        total=sum(buckets.values())
        return 1-sum((v/total)**2 for v in buckets.values())
    return max(remaining,key=lambda j:(information(j),-j))

def inquire(agent,observations,inputs,read_one,limit=6):
    require(0<=limit<=6 and len(inputs)<=512,"Question budget")
    known={key(x)for x,y in observations}
    require(len(known)==len(observations)and not known.intersection(map(key,inputs))and len(set(map(key,inputs)))==len(inputs),"Duplicate evidence")
    rows=list(observations)
    log=[];steps=[];remaining=list(range(len(inputs)))
    hyps,stats=derive(agent,rows);steps.append(stats["tried"])
    for step in range(min(limit,len(inputs))):
        if not hyps:break
        j=query(hyps,inputs,remaining)
        remaining.remove(j)
        x=inputs[j]
        votes=[u.eval_term(t,x)for t,s in hyps]
        y=read_one(j)
        before=len(hyps)
        rows.append([x,y])
        hyps=[r for r,v in zip(hyps,votes)if u.c.same(v,y)]
        log.append(dict(j=j,receipt=key([x,y]),before=before,after=len(hyps),refuted=not u.c.same(votes[0],y)))
        if not hyps:
            hyps,stats=derive(agent,rows)
            steps.append(stats["tried"])
    if hyps and len(steps)<limit+1 and len(rows)>len(observations):
        # Re-evaluate the relative fit to the newly discovered constraints.
        fresh,stats=derive(agent,rows);steps.append(stats["tried"])
        if fresh:hyps=fresh
    answer=None
    if hyps:
        term=hyps[0][0]
        require(all(u.c.same(u.eval_term(term,x),y)for x,y in rows),"Evidence drift")
        answer=agent.describe(term,len(rows[0][0]),False)
    return dict(answer=answer,log=log,steps=steps,unresolved=answer is None)
