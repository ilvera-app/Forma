"""Evidence support isolated from belief, query polarity and authority.

A trusted receiver supplies the digest-to-origin register. It is an input to this
small kernel, never populated from the contents of a candidate observation.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Mapping,Iterable
import hashlib,json

def canonical(x):
    return json.dumps(x,ensure_ascii=True,allow_nan=False,sort_keys=True,separators=(',',':')).encode('ascii')
def tag(x):return hashlib.sha256(canonical(x)).hexdigest()

@dataclass(frozen=True)
class Report:
    scope:str
    name:str
    value:bool
    witness:str
    def __post_init__(self):
        if not all(type(v)is str and v for v in (self.scope,self.name,self.witness))or type(self.value)is not bool:
            raise ValueError('incomplete claim')
    @property
    def key(self):
        return tag(('report.v1',self.scope,self.name,self.value,self.witness))

@dataclass(frozen=True)
class Support:
    yes:frozenset[str]=frozenset()
    no:frozenset[str]=frozenset()
    @property
    def state(self):
        if self.yes and self.no:return 'conflict'
        if self.yes:return 'yes'
        if self.no:return 'no'
        return 'unknown'
    def __invert__(self):return Support(self.no,self.yes)
    def collect(self,other):return Support(self.yes|other.yes,self.no|other.no)
    def export(self):
        return dict(state=self.state,for_origins=sorted(self.yes),against_origins=sorted(self.no))

@dataclass(frozen=True)
class Need:
    name:str
    positive:bool
    def __post_init__(self):
        if type(self.name)is not str or not self.name or type(self.positive)is not bool:raise ValueError('invalid need')

def read(scope:str,reports:Iterable[Report],register:Mapping[str,str]):
    facts={}
    for v in reports:
        if v.scope!=scope:continue
        origin=register.get(v.key)
        if type(origin)is not str or not origin:continue
        prior=facts.get(v.name,Support())
        claim=Support(frozenset((origin,)))
        facts[v.name]=prior.collect(claim if v.value else ~claim)
    return facts

def answer(scope:str,requirements:Iterable[Need],reports:Iterable[Report],register:Mapping[str,str]):
    facts=read(scope,reports,register)
    reasons=[]
    for need in requirements:
        support=facts.get(need.name,Support())
        if not need.positive:support=~support
        reasons.append(dict(name=need.name,positive=need.positive,**support.export()))
    # Keep every missing reason even when another condition already prevents satisfaction.
    if not reasons:raise ValueError('missing requirement')
    statuses={r['state']for r in reasons}
    outcome=next(s for s in ('conflict','no','unknown','yes') if s in statuses)
    return dict(scope=scope,satisfaction=outcome,requirements=reasons)
