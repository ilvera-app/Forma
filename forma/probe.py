"""Ask a bounded, independently observed interface which candidate effects are real.

A query can supply a result. It cannot certify that the request is understood.
This is available only when an actual measuring source has been connected.
"""
from __future__ import annotations

from dataclasses import dataclass,replace
import math
import numpy as np

from .concepts import Term,execute,kind,value,same
from .evidence import Contrast,simplex
from .imagine import Situation
from .paths import canonical,digest,key,require
from .intent import Goal
from .targets import Unit,guest


@dataclass(frozen=True)
class Observation:
    origin:str
    case:str
    answer:object
    record:str

    def summary(self):
        return dict(origin=self.origin,case=self.case,answer=self.answer,evidence=self.record,
                    status="observed",permission=None)


class Interface:
    """A read-only replay of measured calls with no reference implementation in the public view."""
    def __init__(self,producer,rows,replies,record):
        require(bool(producer and record)and len(rows)==len(replies)and 0<len(rows)<=2048,
                "Invalid interface")
        require(all(0<len(r)<=12 and len(r)==len(rows[0]) for r in rows),"Argument mismatch")
        self.__outcomes={}
        public=[]
        for r,v in zip(rows,replies,strict=True):
            raw=[value(x)for x in r]
            answer=value(v)
            case=key(raw)
            if case in self.__outcomes:
                require(same(self.__outcomes[case],answer),"Non-deterministic interface")
            else:
                self.__outcomes[case]=answer
                public.append(raw)
        self.calls=tuple(public)
        self.origin=key([producer,record,key(self.calls)])
        self.record=record
        self.used=set()

    def observe(self,index):
        require(type(index)is int and 0<=index<len(self.calls) and index not in self.used,"Invalid query")
        self.used.add(index)
        claim=key(self.calls[index])
        y=self.__outcomes[claim]
        return Observation(self.origin,claim,y,key([self.record,self.origin,claim,y]))

    def identity(self):
        return dict(id=self.origin,inputs=key(self.calls),producer_evidence=self.record,
                    available=len(self.calls),claimed="recorded calls only")

    @classmethod
    def from_unit(cls,unit):
        rows=unit.checked()
        result,receipt=guest().evaluate([unit])
        require(result[0]is not None and receipt["state"]=="ran","Unavailable execution")
        return cls(unit.name,rows,result[0],key([receipt["program"],receipt["output"],receipt["interpreter"]]))


def candidate_table(rows,terms):
    if not terms:
        return None
    estimates=[]
    for row in rows:
        possible=[]
        for t in terms:
            raw=execute(t,[row])
            possible.append(raw[0]if raw is not None else None)
        estimates.append(possible)
    return estimates


def choose_inputs(terms,utilities,observed,instrument,budget,method="contrast",seed=9603,uncertainty=.5):
    """Ask the most discriminating question or a predeclared baseline at the same cap."""
    require(isinstance(instrument,Interface)and not instrument.used,"Use a new reading window")
    require(type(budget)is int and 0<=budget<=24 and len(terms)==len(utilities),"Probe budget")
    require(method in ("random","ordered","contrast","diverse","uniform"),"Unknown query policy")
    known={key(args):expected for args,expected in observed}
    ids=[i for i,x in enumerate(instrument.calls)if key(x)not in known]
    inputs=[instrument.calls[i]for i in ids]
    if not inputs or not budget:
        return []
    table=candidate_table(inputs,terms)
    contrast=None
    if table is not None:
        z=np.array(utilities,dtype="d")*2.
        if method=="uniform":z*=0
        posterior=simplex(np.exp(z-z.max()))
        contrast=Contrast(table,posterior)
    seen=set()
    transcript=[]
    rng=np.random.default_rng(seed)
    def diverse(available):
        # Numeric magnitude and structural complexity describe how far this call travels.
        def point(r):
            vector=[]
            for x in r:
                if type(x)in (bool,float,int):
                    vector.extend([math.copysign(math.log1p(abs(x)),x),float(not x),0.,0.])
                else:
                    vector.extend([math.log1p(len(x)),float(not x),math.log1p(len(set(map(key,x)))),
                                   float(type(x)is str)])
            return np.array(vector)
        prior=np.stack([point(x) for x,y in observed]+[point(inputs[i]) for i in sorted(seen)])
        values=np.stack([point(inputs[i]) for i in available])
        gap=np.square(values[:,None]-prior).sum(2).min(1)
        return available[int(gap.argmax())]
    for _ in range(min(budget,len(inputs))):
        available=[i for i in range(len(inputs)) if i not in seen]
        if not available:
            break
        gain=None
        if method=="random":
            i=int(rng.choice(available))
        elif method=="ordered":
            i=available[0]
        elif method=="diverse"or contrast is None or contrast.conflict:
            i=diverse(available)
        else:
            i=contrast.choose()
            if i is None:
                # A unanimous forecast is still refutable. Spend the spare query on extrapolation.
                i=diverse(available)
                gain=0.
            else:
                gain=float(contrast.values()[i,0])
        require(i not in seen,"Duplicate observation")
        seen.add(i)
        predictions=table[i]if table else []
        # The next decision is fixed before a previously unseen result is opened.
        before=dict(index=ids[i],call=inputs[i],predictions=predictions,
                    subjects=[p.identity for p in terms],expected_disagreement=gain)
        seal=key(before)
        reply=instrument.observe(ids[i])
        require(reply.case==key(inputs[i]) and reply.origin==instrument.origin,"Unbound response")
        if contrast and not contrast.conflict:
            contrast.observe(i,reply.answer,reply.record)
        survivors=contrast.result()["remaining"]if contrast else []
        transcript.append(dict(question=before,commitment=seal,receipt=reply.summary(),remaining=survivors,
                      contradicted=[t.identity for t,x in zip(terms,predictions)if x is not None and not same(x,reply.answer)]))
    return transcript


def incorporate(board,rows,origin):
    """Observed rows can only narrow the live candidates. Replanning uses the new goal."""
    if not rows:
        return board,False
    base=board.goal
    extra=[]
    sources=[]
    for entry in rows:
        pred=entry["question"]
        answer=entry["receipt"]
        require(answer["origin"]==origin and entry["commitment"]==key(pred) and
                answer["case"]==key(pred["call"]),"Stale or changed probe")
        require(answer["status"]=="observed"and answer["permission"]is None,"Untrusted probe")
        extra.append((pred["call"],answer["answer"]))
        sources.append(dict(kind="independent inquiry",source=answer["evidence"],owner=origin))
    goal=replace(base,examples=[*base.examples,*extra],origins=[*base.origins,*sources])
    sit=Situation(goal.examples)
    retained=[]
    lost=list(board.invalid)
    for proposal in board.options:
        p=sit.observe(proposal.term)
        if p is not None and p.matches:
            retained.append(proposal)
        else:
            lost.append(dict(id=proposal.term.identity,reason="counterexample or unsupported behavior"))
    return replace(board,goal=goal,sit=sit,options=retained,questions=[],invalid=lost,origin=None),not retained
