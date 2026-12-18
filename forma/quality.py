"""Learn which initially successful hypotheses survive the next observation."""
from __future__ import annotations

from collections import Counter
import itertools
from functools import lru_cache
import math
import numpy as np

from .construct import Grounding,LOOKUP,evidence_fit,elaborate,vector
from .imagine import Situation,Search,Point,propose,generalization
from .concepts import Term,execute,shape,same,kind,simplify
from .evidence import Contrast,simplex
from .reason import interventions
from .paths import MODELS,require,key,read,sha
from .mind import Mind,features
from .requirements import examine
from .python_edge import definition


def forecast_space(sit,terms,mass=None,limit=28):
    """Plan a measurement at the most consequential open disagreement."""
    if len(terms)<2:
        return [],None
    inputs=interventions(sit,limit)
    if not inputs:
        return [],None
    replies=[]
    for row in inputs:
        table=[]
        for t in terms:
            effect=execute(t,[row])
            table.append(effect[0] if effect is not None else None)
        replies.append(table)
    return inputs,Contrast(replies,mass)


def behavior(sit,terms):
    """Coverage, variability, causal sensitivity and agreement between distinct concepts."""
    questions=interventions(sit,16)
    if not questions:
        return np.zeros((len(terms),10),dtype="f")
    seen=set(key(v)for v in sit.target)
    inputs={key(a)for row in sit.rows for a in row}
    result=[]
    for t in terms:
        values=[]
        for row in questions:
            output=execute(t,[row])
            values.append(key(output[0]) if output else None)
        result.append(values)
    freq=[Counter(column)for column in zip(*result)]
    diversity=Counter(tuple(r)for r in result)
    features_=[]
    for t,table in zip(terms,result):
        valid=[k for k in table if k]
        n=max(1,len(valid))
        matches=[freq[i][k]/len(terms)for i,k in enumerate(table)if k]
        mass=diversity[tuple(table)]
        features_.append([len(valid)/len(table),len(set(valid))/n,len(set(valid)&seen)/max(1,len(seen)),
          sum(k in seen for k in valid)/n,sum(k in inputs for k in valid)/n,
          mass/len(terms),math.log1p(mass),sum(matches)/n,min(matches,default=0),max(matches,default=0)])
    return np.asarray(features_,dtype="f")


def descriptors(sit,items,grounded,old=None,*,current=None):
    """No known test result beyond the publicly received examples enters this table."""
    terms=[p.t for p in items]
    probes=behavior(sit,terms)
    signals=[]
    for j,p in enumerate(items):
        t=p.t
        seq=list(t.parts())
        literals=[u for u in seq if u.name=="literal"]
        ops=vector(t)
        count=ops.sum()
        active=ops>0
        env=grounded[active]if active.any()else np.zeros(1)
        usage=Counter(c.atom for c in seq if c.name=="input"and c.atom<12)
        operators=Counter(u.name for u in seq if u.args)
        roles=len(t.uses)
        hit=[sum(same(a,b)for a,b in zip(column,sit.target))for column in sit.columns]
        m=len(sit.rows)
        different=len(set(key(v)for v in sit.target))
        kinds=[kind(v)for v in sit.rows[0]]
        output=kind(sit.target[0])
        repeated=len(seq)-len(set(n.identity for n in seq))
        cost=math.log2(1+t.size)
        prior_match=float(old.p[j])if old is not None else .5
        raw=[cost,t.depth,roles,roles/sit.input_n,roles==sit.input_n,
             sum(usage.values()),max(usage.values(),default=0),len(literals),
             len(set(v.identity for v in literals)),sum(not a.atom for a in literals),
             count,len(operators),max(operators.values(),default=0),repeated,
             any(k.name=="choose"and not k.args[0].uses for k in seq),
             sum(c.name=="literal" for c in t.args),any(c.name==t.name for c in t.args),
             float(p.route=="recalled relation"),float(p.route=="lifted composition"),
             float(p.route=="input"),float(p.route=="composition"),
             m,sit.input_n,different,different/m,max(hit)/m,sum(hit)/(m*sit.input_n),
             output in kinds, len(set(kinds)),sum(k=="sequence"for k in kinds),
             output=="boolean",output=="integer",output=="sequence",output=="text",
             evidence_fit(t,grounded),float(env.max()),float(env.min()),float(env.mean()),
             (ops@grounded)/max(1.,count),prior_match,prior_match/cost,p.probability,
             *probes[j],float(t.name=="literal"),float(t.name=="input"),
             float(roles==0),float(t.size<=3),float(len(operators)==1),
             float(bool(current)),len(items)]
        values=np.array(raw,dtype="f")
        signals.append(np.r_[values,ops/np.maximum(count,1),ops*grounded])
    x=np.array(signals,dtype="f")
    # Compact absolute and comparative descriptions. Preserve semantics of the learned channels.
    x=np.sign(x)*np.log1p(abs(x))
    size=176-x.shape[1]
    require(size>=0,"Add a version before widening an observation")
    delta=(x[:,:size]-x[:,:size].mean(0))/np.maximum(.3,x[:,:size].std(0))
    return features(np.hstack((x,delta)))


def inventory(brain,sit,grounded,source=None,recalled=(),budget=320,exploration=.5,method="shared",
              deadline=None,observations=None):
    """One budget covers generic action search and whole lifted hypotheses."""
    extended=budget//3
    if method=="classic":
        extended=0
    base=propose(brain,sit,source,recalled,budget=max(1,budget-extended),
                 method=method,curiosity=exploration,deadline=deadline,max_matches=24,observations=observations)
    if base.reason=="time":
        return base
    remaining=budget-base.evaluated
    candidates=list(base.matches)
    if extended and remaining:
        extra,used,offers=elaborate(sit,grounded,remaining,seen=set(sit.records))
        base.rounds.append(dict(step=len(base.rounds)+1,mode="higher order",
                offered=offers,used=used,matched=len(extra)))
        base.evaluated+=used
        base.offered+=offers
        base.concepts+=len(extra)
        candidates.extend(extra)
    unique={}
    for p in candidates:
        compact=simplify(p.t)
        if compact.identity!=p.t.identity:
            # A syntactically required call in an unreachable branch earns no credit.
            z=Point(compact,p.values,sit.target)
            z.probability=p.probability
            z.route="constant reduction"
            p=z
        unique.setdefault(p.t.identity,p)
    base.matches=list(unique.values())
    return base


def readout(brain,sit,items,grounded,model,method="shared",source=None):
    base=generalization(brain,sit,items)
    v=descriptors(sit,items,grounded,base,current=source)
    prediction=model.read("works",v)
    costs=np.array([math.log2(1+p.t.size)for p in items])
    compatibility=np.array([evidence_fit(p.t,grounded)for p in items])
    roles=np.array([len(p.t.uses)/sit.input_n for p in items])
    support=(roles*.2+.18*compatibility-.17*costs)
    if method=="size":
        scores=-costs
    elif method=="base":
        scores=base.p
    elif method=="support":
        scores=support
    elif method=="raw":
        scores=prediction.logits
    else:
        scores=support+1.5*prediction.p
    return np.asarray(scores),prediction,v


@lru_cache(maxsize=1)
def default_models():
    return Grounding(),Mind(MODELS/"generalize.npz")


def plan(brain,sit,brief,verbal,source=None,recalled=(),budget=320,exploration=.5,method="shared",
         deadline=None,models=None,prior=None,retain=True,decompose="off",patterns="off",others=(),quantities="off",spread=False):
    grounding,general=models or default_models()
    opinion=grounding.read(brief,verbal)
    related=[]
    cost=offers=0
    if prior and budget>=8:
        from .continuity import revise
        related,cost,offers=revise(sit,prior,max(1,budget//3),deadline,others=others)
    reopened=[v.identity for v in others if v.identity in sit.records] if prior and cost else []
    # Reuse the same decomposition inside ordinary goals as in an update learned
    # from consecutive observations. All passes share the original search cap.
    allowance=0
    partial=None
    if quantities!="off"and method=="shared"and budget-cost>=48:
        from . import quantities as quantitative
        if quantitative.available(sit):
            allowance=min(4,(budget-cost)//24)
            partial=[]
    coverage=min(128,(budget-cost)//5)if allowance and spread else 0
    rest=budget-cost-coverage
    reserve=0
    if decompose!="off"and len(sit.rows)>=4 and rest>=48:
        reserve=min(1536,rest*2//3)
    reuse=0
    if patterns in ("effects","types")and method=="shared"and rest>=48:
        # Keep the ordinary path and a smaller split search in the same budget.
        reuse=min(2048,rest*3//5)
        reserve=min(reserve,rest//5)
    base=inventory(brain,sit,opinion,source,recalled,rest-reserve-reuse-allowance,exploration,
                   method,deadline,observations=partial)
    if reuse and not base.matches and not related and base.reason!="time":
        from .recombine import solve
        extra=solve(sit,budget=reuse,mode=patterns,deadline=deadline,used=set(sit.records),observations=partial)
        base.evaluated+=extra.evaluated
        base.offered+=extra.offered
        base.matches.extend(extra.matches)
        base.concepts+=extra.concepts
        base.rounds.append(dict(step=len(base.rounds)+1,mode="compose previously measured effects",
                                   used=extra.evaluated,offered=extra.offered,observed=extra.rounds))
        if extra.matches:base.reason="previously measured effects"
        if extra.reason=="time":base.reason="time"
    if reserve and not base.matches and not related and base.reason!="time":
        from . import partition
        candidate,retry=partition.infer(sit,brain,budget=reserve,learned=decompose=="learned",deadline=deadline)
        base.evaluated+=retry["evaluated"]
        base.offered+=retry["offered"]
        base.matches.extend(candidate)
        base.concepts+=len(candidate)
        base.rounds.append(dict(step=len(base.rounds)+1,mode="infer a distinction between partial answers",
                                     used=retry["evaluated"],offered=retry["offered"],candidate_search=retry))
        if candidate:base.reason="complementary observations"
        if retry["expired"]:base.reason="time"
    if allowance and not base.matches and not related and base.reason!="time":
        if coverage:
            collecting=quantitative.collect(sit,partial,coverage,deadline)
            base.evaluated+=collecting["used"]
            base.offered+=collecting["offered"]
            base.rounds.append(dict(step=len(base.rounds)+1,mode="compare raw participant effects",**collecting))
        extra,work=quantitative.propose(sit,partial,allowance=allowance,mode=quantities,deadline=deadline)
        base.evaluated+=work["used"]
        base.offered+=work["offered"]
        base.matches.extend(extra)
        base.concepts+=len(extra)
        base.rounds.append(dict(step=len(base.rounds)+1,mode="joint numerical explanation",
                                used=work["used"],offered=work["offered"],calculation=work))
        if extra:base.reason="joint numerical explanation"
        if work.get("expired"):base.reason="time"
    require(base.evaluated+cost<=budget,"Mixed search exceeded budget")
    if cost:
        base.rounds.insert(0,dict(step=0,mode="revisit",source=prior.identity,used=cost,
                                  offered=offers,matched=len(related),prefer_continuity=retain,
                                  available_rivals=[v.identity for v in others],
                                  revisited_rivals=reopened))
        base.evaluated+=cost
        base.offered+=offers
        base.matches=list({p.t.identity:p for p in [*base.matches,*related]}.values())
        base.concepts=max(base.concepts,len(base.matches))
    if not base.matches:
        return base,{}
    estimates,forecast,tensor=readout(brain,sit,base.matches,opinion,general,method,source)
    adjustment=np.zeros(len(estimates))
    if prior and retain:
        from .continuity import preference
        adjustment=np.array([preference(prior,p.t) for p in base.matches])
        estimates=estimates+adjustment
    report={p.t.identity:dict(weight=float(estimates[i]),probability=float(forecast.p[i]),
                previous=prior.identity if prior else None,continuity=float(adjustment[i]),
              agreement=float(evidence_fit(p.t,opinion)))for i,p in enumerate(base.matches)}
    base.matches=[base.matches[j]for j in np.argsort(-estimates,kind="stable")]
    return base,report
