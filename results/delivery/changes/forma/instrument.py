"""Discover a local intervention by its measured effect. Code only runs in the guest."""
from __future__ import annotations

import ast
from collections import Counter,defaultdict
from dataclasses import dataclass
import json
import math
import time
import numpy as np

from . import lab
from .amend import Program
from .paths import canonical,digest,key,require,sha
from .python_edge import identifier
from .targets import guest,INTERPRETER_SHA

FAILURES=(SyntaxError,ValueError,TypeError,KeyError,AttributeError,RecursionError,OverflowError,IndexError)


@dataclass(frozen=True)
class Site:
    position:int
    role:str
    node:object
    first:int
    last:int
    original:str

    def summary(self):
        return dict(site=self.position,role=self.role,expression=self.original,line=self.node.lineno,
                    span=[self.first,self.last])


def locate(program):
    statements=[]
    todo=list(reversed(program.target.body))
    while todo:
        n=todo.pop()
        if isinstance(n,(ast.ClassDef,ast.Lambda,ast.FunctionDef)):continue
        if isinstance(n,ast.Return):statements.append(("result",n.value))
        elif isinstance(n,(ast.If,ast.While)):statements.append(("condition",n.test))
        elif isinstance(n,(ast.Assign,ast.AnnAssign,ast.AugAssign)):statements.append(("value",n.value))
        todo.extend(reversed(list(ast.iter_child_nodes(n))))
    selected=[]
    for role,expression in statements:
        if expression is None:continue
        s=program.text(expression)
        if "\n"in s or "#"in s or len(s.encode())>245:continue
        selected.append(Site(len(selected),role,expression,program.start(expression),program.stop(expression),s))
        if len(selected)>=40:break
    return selected


def with_marks(source,target,sites):
    raw=source.encode()
    for s in sorted(sites,key=lambda a:-a.first):
        require(raw[s.first:s.last].decode()==s.original,"Wrong intervention")
        call=("_forma_note("+str(s.position)+",("+s.original+"),_forma_locals())").encode()
        raw=raw[:s.first]+call+raw[s.last:]
    return lab.instrument(ast.parse(raw.decode()),False)


# The guest sees one tiny state intervention per run. It cannot change a reference, a
# project file or the original under test. Only caller-specified columns are returned.
PROBE=lab.NATIVE_WIRE+"""
import json,sys,types
sys.setrecursionlimit(240)
class _Stop(BaseException):pass
def _tick(n):
    global _fuel
    _fuel+=1
    if _fuel>4500:raise _Stop()
def _plain(x):
    if type(x)in (bool,float):return True
    if type(x)is int:return x.bit_length()<=128
    return type(x)is str and len(x)<=256
def _freeze(x):
    if _plain(x):return x
    if type(x)in (list,tuple)and len(x)<=100 and all(_plain(t)for t in x):
        return list(x)
    return None
def _note(i,actual,scope):
    global _fuel
    _tick(None)
    if _listen is not None and _listen!=i:return actual
    seen=_log.setdefault(i,[])
    if len(seen)>=140:raise _Stop()
    v=bool(actual)if i in _tests else actual
    if _listen==i and len(seen)==_where:v=_restore(_switch)
    small={}
    for k in _names:
        if k not in scope:continue
        item=_freeze(scope[k])
        if item is not None:small[k]=item
    seen.append([_freeze(v),small])
    return v
_blob=compile(_instrument,"isolated","exec")
_logs=[]
for _row,_listen,_where,_switch in json.loads(_moves):
    _log={}
    _fuel=0
    try:
        _ns={"_forma_note":_note,"_forma_count":_tick,"_forma_locals":locals}
        exec(_blob,_ns)
        _args=[_restore(x) for x in _row]if _typed else _row
        _result=_ns[_subject](*_args)
        if not _typed and isinstance(_result,types.GeneratorType):raise _Stop()
        _encoded=_capture(_result)
        _item=[True,_encoded if _typed else _result,_log,_fuel]
    except BaseException as e:
        _item=[False,type(e).__name__,_log,_fuel]
    try:
        _short=json.dumps(_item,allow_nan=False,ensure_ascii=True,separators=(',',':'))
        if len(_short)>93000:raise _Stop()
        _logs.append(_short)
    except BaseException:
        _logs.append('[false,"unsupported",{},0]')
print("["+",".join(_logs)+"]")
"""


def unbox(x):
    t,data=x
    if t in ("list","tuple"):return [unbox(a)for a in data]
    if t=="dict":return {k:unbox(v)for k,v in data.items()}
    require(t==type(data).__name__ and t in ("int","float","bool","str","NoneType"),"Wrong scalar")
    return data


@dataclass
class Log:
    ran:bool
    answer:object
    events:dict
    steps:int
    source:str

    def agrees(self,expected):
        return self.ran and lab.equal(self.answer,expected)

    def equivalent(self,old):
        return (self.ran==old["ran"] and
                (lab.equal(self.answer,old["value"])if self.ran else self.answer==old["error"]))


class Observer:
    def __init__(self,source,target,examples,typed):
        lab.limits(source,target)
        self.source=source
        self.target=target
        self.typed=typed
        self.calls=[a for a,y in examples]
        self.goals=[y for a,y in examples]
        self.program=Program(source,target)
        self.sites=locate(self.program)
        self.names=tuple(k for k in self.program.bindings if identifier(k))[:18]
        self.guards=tuple(s.position for s in self.sites if s.role=="condition")
        self.script=with_marks(source,target,self.sites)
        self.traces=[]
        self.receipts=[]
        self.experiments=[]
        self.fuel=0

    def observe(self,changes):
        verification=guest()
        def run(batch):
            moves=canonical([(self.calls[i],site,occurrence,to)for i,site,occurrence,to in batch]).decode()
            script=(f"_moves={moves!r}\n_subject={self.target!r}\n_tests={self.guards!r}\n"
                    f"_instrument={self.script!r}\n_names={self.names!r}\n_typed={self.typed!r}\n"+PROBE)
            require(len(script.encode())<900000,"Observation capacity")
            with verification.lock:
                state,raw,err,cost=verification._run(script)
            self.fuel+=cost
            receipt=dict(experiment=key(batch),interpreter=INTERPRETER_SHA,program=digest(script.encode()),
                  outcome=digest(raw),diagnostic=digest(err),fuel=cost,state=state)
            self.receipts.append(receipt)
            data=None
            if state=="ran":
                try:
                    data=json.loads(raw)
                    require(type(data)is list and len(data)==len(batch),"Truncated run")
                except (ValueError,TypeError,RecursionError):data=None
            if data is None and len(batch)>1:
                k=len(batch)//2
                return run(batch[:k])+run(batch[k:])
            if data is None:data=[[False,"no observation",{},0]]
            return [Log(ok,answer,{int(k):v for k,v in log.items()},steps,key([receipt,i]))
                       for i,(ok,answer,log,steps)in enumerate(data)]
        return [v for i in range(0,len(changes),8)for v in run(changes[i:i+8])]

    def original(self,received):
        require(len(received)==len(self.calls)and self.sites,"No baseline")
        self.traces=self.observe([(i,None,None,None) for i in range(len(self.calls))])
        require(all(o.equivalent(k)for o,k in zip(self.traces,received,strict=True)),
                "Instrumentation changed the observed behavior")
        return [i for i,t in enumerate(self.traces)if not t.agrees(self.goals[i])]

    def propose(self,bad,maximum=48,site_limit=6):
        useful=[]
        for s in self.sites:
            visits=[t.events.get(s.position,[])for t in self.traces]
            if any(not visits[i]for i in bad):continue
            if any(any(v is None for v,m in group)for group in visits):continue
            if sum(map(len,visits))>128:continue
            coverage=sum(bool(a)for a in visits)
            useful.append((coverage,-s.node.lineno,s))
        useful.sort(key=lambda t:(t[0],t[1],t[2].first))
        ordered=[]
        for role in ("result","condition","value"):
            eligible=[x[2]for x in useful if x[2].role==role]
            if eligible:ordered.append(eligible[0])
        ordered.extend(x[2]for x in useful if x[2]not in ordered)
        ordered=ordered[:site_limit]
        tests=[]
        for place in (-1,0):
            for site in ordered:
                j=site.position
                for i in bad:
                    seen=self.traces[i].events[j]
                    if place==0 and len(seen)==1:continue
                    k=place if place>=0 else len(seen)-1
                    old=seen[k][0]
                    if site.role=="result":
                        estimate=self.goals[i] if self.typed else lab.literal(self.goals[i])
                    elif type(old)is bool:
                        estimate=lab.literal(not old)
                    elif type(old)is int:
                        estimate=lab.literal(old+1)
                    else:continue
                    tests.append((i,j,k,estimate))
        initial=tests[:maximum]
        solutions=defaultdict(list)
        extra=[]
        def ask(batch,linear):
            for (i,j,k,to),record in zip(batch,self.observe(batch),strict=True):
                present=self.traces[i]
                match=record.agrees(self.goals[i])
                self.experiments.append(dict(row=i,site=j,visit=k,achieved=match,response=record.source,
                     possible=key(to),measured=key(record.answer),ran=record.ran))
                if match:
                    # Only a trajectory which actually visited the perturbed site is informative.
                    if len(record.events.get(j,[]))>k:solutions[j,i].append(record)
                elif linear and self.sites[j].role=="value"and record.ran and present.ran:
                    start=present.events[j][k][0]
                    y,alt,actual=(unbox(t) if self.typed else t for t in (present.answer,record.answer,self.goals[i]))
                    if not all(type(v)is int for v in (start,y,alt,actual)):continue
                    slope=alt-y
                    if not slope or (actual-y)%slope:continue
                    new=start+(actual-y)//slope
                    if new!=start and new.bit_length()<=128:extra.append((i,j,k,lab.literal(new)))
        ask(initial,True)
        ask(extra[:maximum-len(initial)],False)
        require(len(self.experiments)<=maximum,"Over budget")
        examples=[]
        for s in ordered:
            j=s.position
            if any(not solutions[j,i]for i in bad):continue
            traces=[solutions[j,i][0]if i in bad else t for i,t in enumerate(self.traces)]
            events=[e for t in traces for e in t.events.get(j,())]
            if not events or len(events)>128 or any(v is None for v,env in events):continue
            variables=[k for k in self.names if all(k in env for v,env in events)]
            relevant={a.id for a in ast.walk(s.node)if isinstance(a,ast.Name)}
            variables=sorted(variables,key=lambda n:n not in relevant)[:12]
            if not variables:continue
            examples.append((s,variables,[([env[k]for k in variables],x)for x,env in events]))
        return examples

    def receipt(self):
        return dict(source=digest(self.source.encode()),target=self.target,observed=key([self.calls,self.goals]),
            typed=self.typed,sites=[v.summary()for v in self.sites],instrument=digest(self.script.encode()),
            original=[v.source for v in self.traces],changes=self.experiments,cost=self.fuel,proof=self.receipts,
            standing="possible explanation only",permission=None)
