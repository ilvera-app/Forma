"""One inference path for anonymous examples from any supported project."""
import numpy as np
from . import unified_search as u,unified_memory as m,unified_rank as rank,apprentice
from .paths import *
from collections import Counter

class Student:
    def __init__(self,local=STATE/"common",out=HOME/"results/induce"):
        teacher=read(out/"teacher.json")
        memory=read(out/"memory.json");selector=read(out/"selector.json")
        require(sha(u.__file__)==teacher["engine"]and memory["engine"]==sha(m.__file__)and
            memory["features"]==sha(rank.__file__)and selector["memory"]==sha(out/"memory.json"),"Changed engine")
        require(sha(local/"memory.json")==memory["model"]and sha(local/"survival.npz")==selector["model"],"Changed model")
        self.bank=m.Bank(**read(local/"memory.json"))
        self.model=apprentice.Forest(local/"survival.npz")
        self.roots={t.identity for row in self.bank.decoded for t in row}
        self.taught={t.identity for row in self.bank.decoded for t in row[:1]}

    def describe(self,t,n,reused):
        parts=list(t.parts())
        shared={v.identity for v in parts if v.size>=3 and v.identity in self.roots}
        return dict(text=u.print_program(t,n),term=t.code,size=t.size,
             names=sorted(set(q.name for q in parts if q.args)),retrieved=reused,
             in_archive=t.identity in self.roots,known_program=t.identity in self.taught,
             nested=any(v.args and any(k.args for k in v.args)for v in parts),
             new_composition=t.identity not in self.roots and bool(shared),pieces=len(shared))
    def decide(self,observations,limit=u.BOUND):
        rows=sorted(observations,key=canonical);n=len(rows[0][0])
        knowledge,freq=self.bank.consult(rows)
        terms,stats=u.search(rows,knowledge,limit)
        out=dict(stats=stats,short=None,student=None)
        if terms:
            x=rank.describe(rows,terms,stats,knowledge[1],freq)
            scores=self.model.predict_proba(x)[:,1]
            j=int(scores.argmax())
            out.update(short=self.describe(terms[0],n,0 in stats["reused"]),
               student=self.describe(terms[j],n,j in stats["reused"]),confidence=float(scores[j]),
               count=len(terms),probes=len(rank.probes(rows))*len(terms))
        return out
    def compare(self,examples,limit=u.BOUND):
        terms,work=u.search(examples,None,limit)
        base=self.describe(terms[0],len(examples[0][0]),False)if terms else None
        return dict(self.decide(examples,limit),base=base,plain_cost=work)
