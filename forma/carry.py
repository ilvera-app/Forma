"""Persist provisional programs and the evidence that supports or refutes each one.

No task names, expected future values or source code participate in ranking.
The score is an ordering heuristic. Only a new observation can disprove a candidate.
"""
import math
from collections import Counter
import numpy as np
from . import unified_search as u, unified_rank as rank, concepts as c
from .paths import canonical, key, require, sha, HOME, read, seal
from .imagine import Situation

POLICIES=("scratch","retain","build")
CAP=4000
KEEP=64

def version():
    return key([sha(__file__),sha(HOME/"results/induce/selector.json"),
                sha(u.__file__),sha(rank.__file__),sha(c.__file__)])

def load_history(record,scope,rows,policy,stamp):
    if record is None:return [],[],[]
    require(policy!="scratch"and record["scope"]==scope and record["policy"]==policy,"Wrong memory scope")
    require(record["engine"]==stamp,"Incompatible memory")
    n=record["observed"]
    require(n<len(rows)and record["evidence"]==key(rows[:n]),"Evidence changed. Rebuild from current observations.")
    old=[c.Term.read(t)for t in record["live"]]
    require(len(old)<=KEEP and len(set(old))==len(old),"Malformed memory")
    return old,list(record["refuted"]),[c.Term.read(t)for t in record["pieces"]]

def fragments(terms,history):
    # Exclude unbound loop locals and preserve nested subtrees of refuted ideas.
    counts=Counter()
    for i,t in enumerate(terms):
        for p in set(t.parts()):
            if p==t or not p.uses or max(p.uses)>=14 or not 3<=p.size<=10:continue
            counts[p]+=1/(1+i)**.5
    for p in history:counts[p]+=.25
    return sorted(counts,key=lambda t:(-counts[t],u.order(t)))[:24]

def repairs(failed,d,blocked):
    # Interleave edits of failing hypotheses. A one-node change has to earn its own support.
    atoms=tuple(u.A(j)for j in range(d))+u.CONSTANTS
    streams=[iter(c.local_changes(t,atoms))for t in failed[:6]
             if not any(z.name in u.BINDS for z in t.parts())]
    seen=set(blocked)
    while streams:
        next_streams=[]
        for stream in streams:
            for candidate in stream:
                if not candidate.uses or candidate in seen or candidate.size>18:continue
                seen.add(candidate)
                yield candidate
                next_streams.append(stream)
                break
        streams=next_streams

def counterexample(t,rows):
    for j,(x,y)in enumerate(rows):
        v=u.eval_term(t,x)
        if not c.same(v,y):
            return dict(term=t.identity,index=j,observation=key([x,y]),
                        cause="unknown"if v is None else "contradiction",prediction=key(v))
    return None

def step(student,scope,rows,policy,previous=None,stamp=None):
    require(policy in POLICIES,"Unknown condition")
    require(2<=len(rows)<=128 and 1<=len(rows[0][0])<=4,"Unsupported observations")
    require(len({key(x)for x,y in rows})==len(rows),"Repeated call")
    Situation(rows)
    stamp=stamp or version()
    old,ledger,prior=load_history(previous,scope,rows,policy,stamp)
    sorted_rows=sorted(rows,key=canonical)
    (archive,weights),frequency=student.bank.consult(sorted_rows)
    live=[];failed=[];new_errors=[]
    for t in old:
        failure=counterexample(t,rows)
        if failure is None:live.append(t)
        else:
            failed.append(t);new_errors.append(failure)
    learned=fragments(live+failed,prior)if policy=="build"else []
    additions=[p for p in learned if p not in archive]
    memory=(additions+archive)[:96]
    corrections=[];examined=0
    if policy=="build":
        for candidate in repairs(failed,len(rows[0][0]),old):
            if examined==96:break
            examined+=1
            if counterexample(candidate,rows)is None:
                try:u.print_program(candidate,len(rows[0][0]))
                except u.FAULT:continue
                corrections.append(candidate)
    budget=CAP-len(old)-examined
    terms,stats=u.search(sorted_rows,(memory,weights),budget)
    cost=stats["tried"]+len(old)+examined
    require(cost<=CAP,"Proposal cap exceeded")
    reused={terms[j]for j in stats["reused"]}
    # Exact candidates are rechecked on every call, even if they fell out of this round's search.
    union=set(terms+live+corrections)
    ranked=[];sources=[];confidence=[]
    if union:
        pool=sorted(union,key=u.order)
        stats["reused"]=[j for j,t in enumerate(pool)if t in reused]
        x=rank.describe(sorted_rows,pool,stats,weights,frequency)
        scores=student.model.predict_proba(x)[:,1]
        for j in np.argsort(-scores,kind="stable")[:KEEP]:
            t=pool[j]
            ranked.append(t);confidence.append(float(scores[j]))
            sources.append("search"if t in terms else "retained"if t in live else "repair")
    # Keep historical hypotheses alive under width pressure when selecting the next memory.
    store=list(dict.fromkeys(ranked[:1]+live+ranked))[:KEEP]
    pieces=fragments(ranked+failed,learned)if policy=="build"else []
    state=dict(scope=scope,policy=policy,observed=len(rows),engine=stamp,evidence=key(rows),
               parent=key(previous)if previous else None,live=[t.code for t in store],
               pieces=[p.code for p in pieces],refuted=ledger+new_errors)
    chosen=ranked[0]if ranked else None
    return dict(state=state,proposal=u.print_program(chosen,len(rows[0][0]))if chosen else None,
           source=sources[0]if chosen else "hold",score=confidence[0]if chosen else None,
           stats=dict(cost=cost,search=stats["tried"],rechecked=len(old),survived=len(live),rejected=len(failed),
                 contradicted=sum(r["cause"]=="contradiction"for r in new_errors),
                 edited=examined,repairs=len(corrections),injected=len(additions),
                 built=bool(chosen and any(p in additions and p!=chosen for p in chosen.parts())),
                 saved=len(set(live)-set(terms)),candidates=len(union),
                 simulated=len(union)*len(rank.probes(rows))))

class Journal:
    """Immutable versions. A checkpoint handle is its content digest."""
    def __init__(self,root,student):
        self.root=root
        self.student=student
        self.stamp=version()

    def advance(self,scope,rows,parent=None,policy="build"):
        prev=None
        if parent:
            require(len(parent)==64 and all(t in "0123456789abcdef"for t in parent),"Invalid handle")
            f=self.root/(parent+".json")
            require(sha(f)==parent,"Corrupted checkpoint")
            prev=read(f)
        result=step(self.student,scope,rows,policy,prev,self.stamp)
        state=result["state"]
        token=key(state)
        seal(self.root/(token+".json"),state)
        return token,result
