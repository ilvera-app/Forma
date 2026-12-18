"""Learn which actions a process treats alike, then which histories it treats alike.

The only way to discover a difference is to measure it. Merging actions
provisionally can reduce work but can also hide behavior, so always expand
the final prediction back to the original alphabet before judging it.
"""
from __future__ import annotations

from collections import Counter
import math
import random

from .dynamics import Dynamics,Instrument,Exhausted,Student,word
from .rehearse import practice
from .paths import key,require


class Roles:
    def __init__(self,reader):
        self.reader=reader
        self.contexts=[]
        self.names=tuple(0 for _ in range(reader.width))
        self.classes=(0,)
        self.steps=[]
        self.actions=tuple(range(reader.width))
        self.attempts=[]
        self.model=None
        self.stop=None

    def classify(self,left,right):
        """One new experiment against every action, paid from the same observation budget."""
        ids={}
        before=self.names
        effect=tuple(self.reader(left+(a,)+right)for a in self.actions)
        categories=tuple(ids.setdefault(pair,len(ids))for pair in zip(before,effect,strict=True))
        if categories!=before:
            self.contexts.append(dict(left=left,right=right,responses=effect))
            self.names=categories
            self.classes=tuple(categories.index(i)for i in range(len(ids)))
            self.steps.append(dict(roles=len(ids),calls=self.reader.cost))
            return True
        return False

    def discover(self,examples,seed):
        self.classify((),())
        special=list(examples)
        for t in special:self.reader(t)
        if len(self.classes)==self.reader.width:return
        counts=Counter(self.reader.responses.values())
        # Preserve early examples while giving rare outcomes the first opportunity to split events.
        cases={}
        for t in special:
            if t:
                cases.setdefault(self.reader.responses[t],t)
        if not cases:
            for t,y in self.reader.responses.items():
                if t:cases.setdefault(y,t)
        queue=[]
        rng=random.Random(seed)
        for y in sorted(cases,key=lambda value:counts[value]):
            seq=cases[y]
            ix=list(range(len(seq)))
            rng.shuffle(ix)
            queue.extend((seq[:i],seq[i+1:]) for i in ix)
        # One short context can reveal different long-term effects of the same visible reply.
        if self.reader.width<=16:
            queue.extend(((),(a,))for a in self.actions)
            queue.extend(((a,),())for a in self.actions)
        ceiling=max(self.reader.cost,min(int(.44*self.reader.budget),
                              self.reader.cost+int(.26*self.reader.budget)))
        for left,right in queue:
            if len(self.classes)==self.reader.width or self.reader.cost+self.reader.width>ceiling:break
            self.classify(left,right)

    def decode(self,history):
        return tuple(self.classes[k] for k in history)

    def encode(self,history):
        return tuple(self.names[k]for k in history)

    def repair(self,original):
        """Find a concrete event replacement which destroyed the predicted effect."""
        mapped=self.decode(self.encode(original))
        known=self.reader(original)
        if self.reader(mapped)==known:return False
        lo,hi=0,len(mapped)
        while hi-lo>1:
            mid=(lo+hi)//2
            if self.reader(mapped[:mid]+original[mid:])==known:
                lo=mid
            else:
                hi=mid
        left,right=mapped[:lo],original[hi:]
        require(self.classify(left,right),"Counterexample did not split the action classes")
        return True

    def lift(self,model):
        if model is None:return None
        return Dynamics(model.output,tuple(tuple(row[t]for t in self.names)for row in model.transitions))

    def learn(self,experience=(),*,seed=211,drive=.5):
        original=[]
        for x in experience:
            original.append(word(x,self.reader.width))
            require(len(original)<=self.reader.budget,"Input experience exceeds total budget")
        try:
            self.discover(original,seed)
            # Retain rare representatives, not the identity of the source application.
            representatives={}
            for x in original:
                representatives.setdefault(self.reader(x),x)
            episodes=list(representatives.values())
            for j in range(8):
                proposed=False
                if len(self.classes)<self.reader.width:
                    rare=Counter(self.reader.responses.values())
                    probes=sorted(list(self.reader.responses),key=lambda x:rare[self.reader.responses[x]])
                    for x in probes[:min(64,self.reader.budget//16)]:
                        if self.repair(x):
                            proposed=True
                            break
                if proposed:continue
                have=self.reader.cost
                reserve=self.reader.budget-have
                if reserve<=0:break
                # A budget of separate forecasts. The outer reader is the authoritative counter.
                cap=min(self.reader.budget,reserve+min(128,have))
                channel=Instrument(len(self.classes),lambda xs:self.reader(self.decode(xs)),
                                key([self.reader.identity,self.names]),cap)
                s=Student(channel)
                initial=tuple(self.encode(t)for t in episodes)
                m=practice(s,initial,seed=seed,drive=drive)
                self.model=self.lift(m)
                self.attempts.append(dict(roles=len(self.classes),summary=s.summary(),observation_count=self.reader.cost))
                if not self.model or self.reader.cost>=self.reader.budget:break
                refutation=next((x for x,y in self.reader.responses.items()if self.model.forecast(x)!=y),None)
                if refutation is None:break
                episodes.append(refutation)
                if not self.repair(refutation)and self.reader.cost==have:break
            self.stop="finished"
        except Exhausted as err:self.stop=str(err)
        return self.model

    def summary(self):
        conflicts=sum(not self.model or self.model.forecast(x)!=y for x,y in self.reader.responses.items())
        return dict(actions=len(self.names),roles=len(self.classes),identities=self.names,tests=self.contexts,
                    changes=self.steps,attempts=self.attempts,remaining_conflicts=conflicts,reason=self.stop)
