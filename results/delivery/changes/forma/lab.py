"""Measure small read-only routines in the existing isolated Python guest.

Two paths are kept distinct. Investigation includes statement probes and a
step cap. Final checks run the original proposed text without probe injection.
No source, expression or import from a project is executed by the host.
"""
from __future__ import annotations

import ast
from collections import defaultdict
from dataclasses import dataclass
import itertools
import json
import math
import time
import warnings

from .paths import canonical,key,digest,require,sha
from .project import parse_python
from .python_edge import identifier
from .targets import guest,INTERPRETER_SHA

LIBRARIES={"collections","heapq","itertools","functools","math","bisect","operator","string","statistics"}
DENY={"eval","exec","globals","locals","compile","input","print","help","exit","quit","open","vars","dir",
      "getattr","delattr","setattr","type","super","memoryview","breakpoint","license","credits","copyright"}
ILLEGAL=(ast.Global,ast.Nonlocal,ast.AsyncFunctionDef,ast.ClassDef,ast.With,ast.AsyncWith,ast.AsyncFor,
         ast.Await,ast.NamedExpr)


def limits(text,target):
    """Filter the supported source fragment independently of its proposer."""
    require(isinstance(text,str)and len(text.encode())<=64000 and identifier(target),"Unsupported routine")
    tree=parse_python(text)
    require(tree and sum(isinstance(n,ast.FunctionDef)and n.name==target for n in tree.body)==1,
            "No unique target")
    require(all(isinstance(n,(ast.FunctionDef,ast.Import,ast.ImportFrom)) or
                isinstance(n,ast.Expr)and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str)
                for n in tree.body),"Module initialization outside scope")
    def check(name):
        require(name and name not in DENY and not name.startswith(("__","_forma_")),"Unsupported name")
    size=0
    for node in ast.walk(tree):
        size+=1
        require(not isinstance(node,ILLEGAL),"Unsupported syntax")
        if isinstance(node,ast.FunctionDef):
            check(node.name)
            require(not node.decorator_list,"Decorated source is outside the experiment")
        if isinstance(node,(ast.Import,ast.ImportFrom)):
            if isinstance(node,ast.ImportFrom):
                postponed=(node.module=="__future__" and len(node.names)==1 and
                           node.names[0].name=="annotations" and not node.names[0].asname)
                require((postponed or node.module in LIBRARIES) and node.level==0,"Unavailable module")
            else:require(all(k.name in LIBRARIES for k in node.names),"Unavailable module")
            for alias in node.names:
                require(alias.name!="*"and not alias.name.startswith("_"),"Unsupported import")
                check(alias.asname or alias.name)
        if isinstance(node,ast.Name):check(node.id)
        if isinstance(node,ast.arg):check(node.arg)
        if isinstance(node,ast.Attribute):
            require(not node.attr.startswith("_")and isinstance(node.ctx,ast.Load),"Unsupported attribute")
        if isinstance(node,ast.Call):
            require(isinstance(node.func,(ast.Name,ast.Attribute)),"Unsupported callable")
    require(size<=4500,"Program size limit")
    return tree


def instrument(tree,coverage):
    """Insert measurements inside every live function, or only recursive and loop boundaries."""
    def tick(n):
        pos=ast.Expr(value=ast.Call(func=ast.Name(id="_forma_count",ctx=ast.Load()),
                    args=[ast.Constant(value=n.lineno)],keywords=[]))
        return ast.copy_location(pos,n)
    for node in list(ast.walk(tree)):
        if not isinstance(node,(ast.FunctionDef,ast.For,ast.While,ast.If,ast.Try,ast.ExceptHandler,ast.match_case)):
            continue
        for field in ("body","orelse","finalbody"):
            if not getattr(node,field,None):continue
            children=[]
            for j,n in enumerate(getattr(node,field)):
                if coverage or (not j and isinstance(node,(ast.FunctionDef,ast.For,ast.While))and field=="body"):
                    children.append(tick(n))
                children.append(n)
            setattr(node,field,children)
    return ast.unparse(ast.fix_missing_locations(tree))


def sample(x,depth=0):
    require(depth<=9,"Deep observation")
    if type(x)in (type(None),bool):return x
    if type(x)is int:
        require(x.bit_length()<=1024,"Integer outside bounds")
        return x
    if type(x)is float:
        require(math.isfinite(x),"Nonfinite example")
        return x
    if type(x)is str:
        require(len(x)<=16000,"Large string")
        return x
    if type(x)in (list,tuple):
        require(len(x)<=3200,"Large sequence")
        return [sample(t,depth+1)for t in x]
    if type(x)is dict:
        require(len(x)<=256 and all(type(k)is str for k in x),"Map outside scope")
        return {k:sample(v,depth+1)for k,v in x.items()}
    raise ValueError("Unsupported observation type")


def equal(x,y):
    # JSON sequence semantics, exact numeric comparisons with booleans kept distinct.
    if type(x)in(int,float)and type(y)in(int,float):return x==y
    if type(x)!=type(y):return False
    if type(x)is list:return len(x)==len(y)and all(equal(a,b)for a,b in zip(x,y))
    if type(x)is dict:return x.keys()==y.keys()and all(equal(x[k],y[k])for k in x)
    return x==y


GUEST="""
import itertools, json, types, sys
sys.setrecursionlimit(240)
class _Over(BaseException):pass
def _tick(n):
    global _fuel
    _fuel+=1
    if _fuel>_maximum:raise _Over()
    if _observe:_visited[n]=_visited.get(n,0)+1
def _invoke(source,name):
    ns={'_forma_count':_tick}
    exec(source,ns)
    return ns[name]
def _read(fn,args):
    global _visited,_fuel
    _visited={}
    _fuel=0
    try:
        v=fn(*args)
        if isinstance(v,types.GeneratorType):
            v=list(itertools.islice(v,3201))
        if type(v)not in (int,float,bool,str,list,tuple,dict,type(None)):raise TypeError()
        if type(v)in (str,tuple,list,dict)and len(v)>16000:raise _Over()
        raw=json.dumps(v,allow_nan=False,ensure_ascii=True,separators=(',',':'))
        if len(raw)>60000:raise _Over()
        # Compare the same JSON boundary used by the independent reader.
        # Nested tuples must round-trip before a list-valued example can reject them.
        return [True,json.loads(raw) if _early else v,_visited,_fuel]
    except BaseException as e:
        return [False,type(e).__name__,_visited,_fuel]
_answers=[]
for _source in _sources:
    _out=[]
    for _args in json.loads(_cases):
        _visited={}
        _fuel=0
        try:
            _fn=_invoke(_source,_name)
            _out.append(_read(_fn,_args))
        except BaseException as _e:
            _out.append([False,type(_e).__name__,{},_fuel])
        if _early and (not _out[-1][0] or _out[-1][1]!=_expected[len(_out)-1]):break
    _answers.append(_out)
print(json.dumps(_answers,allow_nan=False,separators=(',',':')))
"""



def literal(x,depth=0):
    """Describe exact Python types on a JSON wire. No reconstruction with eval."""
    require(depth<=6,"Literal outside scope")
    t=type(x)
    if t in (int,float,bool,str,type(None)):return [t.__name__,sample(x)]
    if t in (tuple,list):
        require(len(x)<=3200,"Literal size")
        return [t.__name__,[literal(c,depth+1) for c in x]]
    if t is dict:
        require(len(x)<=256 and all(type(k)is str for k in x),"Map outside scope")
        return ["dict",{k:literal(v,depth+1)for k,v in x.items()}]
    raise ValueError("Unsupported literal")


def typed_rows(observations):
    """Produce input, outcome pairs suitable for an exact_types investigation."""
    return [([literal(x)for x in args],literal(answer))for args,answer in observations]


NATIVE_WIRE="""
def _restore(v):
    tag,data=v
    if tag=="tuple":return tuple(map(_restore,data))
    if tag=="list":return list(map(_restore,data))
    if tag=="dict":return {k:_restore(y)for k,y in data.items()}
    if type(data).__name__==tag and tag in ("int","float","bool","str","NoneType"):return data
    raise TypeError("unknown tag")
def _capture(value,depth=0):
    if depth>6:raise TypeError("depth")
    t=type(value)
    if t in (str,int,float,bool,type(None)):return [t.__name__,value]
    if t in (tuple,list)and len(value)<=3200:
        return [t.__name__,[_capture(q,depth+1) for q in value]]
    if t is dict and len(value)<=256 and all(type(k)is str for k in value):
        return ["dict",{k:_capture(q,depth+1)for k,q in value.items()}]
    raise TypeError("unrepresentable result")
"""

# The same guest, receipt and budget, preserving nested container types.
TYPED=NATIVE_WIRE+GUEST.replace("v=fn(*args)","v=_capture(fn(*[_restore(x) for x in args]))")


@dataclass
class Batch:
    source:str
    name:str
    calls:list
    results:list
    origin:dict

    def summary(self):
        return dict(source=self.source,target=self.name,input=key(self.calls),
                    observed=self.results,producer=self.origin)

    def flags(self,wanted):
        good=[v["ran"] and equal(v["value"],y) for v,y in zip(self.results,wanted)]
        return good+[False]*(len(wanted)-len(good))

    def matched(self,wanted):
        return bool(self.results and len(self.results)==len(wanted) and all(self.flags(wanted)))


def execute(programs,target,calls,*,mode="exact",maximum=360,expected=None,size=12,exact_types=False):
    """Batch independent proposals. A budget fault is an unknown, never a successful observation."""
    require(mode in ("trace","limited","exact") and 0<maximum<=80000 and 0<size<=64,"Invalid execution limits")
    require(0<len(calls)<=512 and len(programs)<=512,"Execution count")
    inputs=sample(calls)
    require(all(type(row)is list and len(row)<=32 for row in inputs),"Unsupported call")
    expected=sample(expected)
    require(expected is None or len(expected)==len(inputs),"Missing expected value")
    packed=canonical(inputs).decode()
    require(len(packed)<360000,"Large input")
    runtime=guest()
    output=[None]*len(programs)
    subscriptions=[]
    common=dict(interpreter=INTERPRETER_SHA,mode=mode,target=target,inputs=key(inputs),limits=maximum)
    if exact_types:common.update(encoding="python.literals.1")
    sources={}
    for i,program in enumerate(programs):
        tag=digest(program.encode())
        try:
            tree=limits(program,target)
            sources[i]=instrument(tree,mode=="trace") if mode!="exact"else program
        except (ValueError,SyntaxError,RecursionError,OverflowError)as e:
            output[i]=Batch(tag,target,inputs,[],dict(**common,state="rejected",reason=str(e)[:160]))

    def run(ids):
        if not ids:return
        entries=[sources[i]for i in ids]
        stem=(f"_sources={entries!r}\n_name={target!r}\n_cases={packed!r}\n"
              f"_maximum={maximum}\n_observe={mode=='trace'}\n_early={expected is not None}\n"
              f"_expected={expected!r}\n")
        script=stem+(TYPED if exact_types else GUEST)
        status="size limit"
        fuel=0
        out=err=b""
        if len(script.encode())<900000:
            with runtime.lock:
                status,out,err,fuel=runtime._run(script)
        response=None
        if status=="ran":
            try:
                response=json.loads(out)
                require(len(response)==len(ids)and all(0<len(b)<=len(inputs)for b in response),"Incomplete reply")
            except (TypeError,IndexError,ValueError,OverflowError,RecursionError):
                response=None
                status="incomplete"
        proof=dict(**common,state=status,script=digest(script.encode()),fuel=fuel,
                   guest_output=digest(out),diagnostic=digest(err))
        subscriptions.append(proof)
        if response is None and len(ids)>1:
            mid=len(ids)//2
            run(ids[:mid])
            run(ids[mid:])
            return
        for offset,i in enumerate(ids):
            answers=[]
            specific=dict(proof,slot=offset,executed=digest(entries[offset].encode()))
            if response is not None:
                try:
                    for success,val,visited,work in response[offset]:
                        require(type(success)is bool,"Bad observation")
                        answers.append(dict(ran=success,value=sample(val)if success else None,
                            error=None if success else str(val)[:60],lines=visited,effort=work))
                except (TypeError,IndexError,ValueError,RecursionError):
                    specific["state"]="unsupported result"
                    answers=[]
            output[i]=Batch(digest(programs[i].encode()),target,inputs,answers,specific)
    ids=list(sources)
    for i in range(0,len(ids),size):run(ids[i:i+size])
    accounting=dict(versions=len(programs),calls=len(inputs),batches=len(subscriptions),
             observed=sum(len(o.results)for o in output),fuel=sum(r["fuel"]for r in subscriptions),
             receipt=key(subscriptions),unknown=sum(not v.results for v in output))
    return output,accounting


def coverage(baseline,wanted):
    flags=baseline.flags(wanted)
    counts=defaultdict(lambda:[0,0])
    for result,ok in zip(baseline.results,flags):
        for k in result["lines"]:counts[int(k)][int(ok)]+=1
    bad=len(wanted)-sum(flags)
    scores={}
    for line,(fail,good)in counts.items():
        scores[line]=dict(failing=fail,passing=good,
                          suspicion=fail/math.sqrt(max(1,bad)*(fail+good)))
    return dict(lines=scores,observed=len(baseline.results),accept=flags,failing=bad,
                measured=all(v["error"]!="_Over"for v in baseline.results))


SCOUT=GUEST.split("_answers=[]",1)[0]+"""
_responses=[]
for _program,_target,_examples in json.loads(_inbox):
    _rows=[]
    for _args in _examples:
        _visited={}
        _fuel=0
        try:
            _fn=_invoke(_program,_target)
            _rows.append(_read(_fn,_args))
        except BaseException as _e:
            _rows.append([False,type(_e).__name__,{},_fuel])
    _responses.append(_rows)
print(json.dumps(_responses,allow_nan=False,separators=(',',':')))
"""


def group(tasks, size=20):
    """Measure separate pure functions with unrelated inputs, within one guest per group.

    Each invocation receives its own argument values and namespace. This
    accelerates discovery. A proposal still requires its own independent check.
    A budget failure splits the group instead of losing evidence for neighbors.
    """
    require(1<=size<=48 and 0<len(tasks)<=4096,"Inspection width")
    runtime=guest()
    prepared=[]
    for raw,target,arguments in tasks:
        limits(raw,target)
        calls=sample(arguments)
        require(0<len(calls)<=512 and all(type(r)is list and len(r)<=32 for r in calls),"Invocation")
        prepared.append([raw,target,calls])
    answers=[None]*len(tasks)
    bills=[]
    def invoke(positions):
        inbox=canonical([prepared[i] for i in positions]).decode()
        code=f"_inbox={inbox!r}\n_maximum=0\n_observe=False\n_early=False\n"+SCOUT
        state="size limit"
        fuel=0
        out=err=b""
        if len(code.encode())<900000:
            with runtime.lock:
                state,out,err,fuel=runtime._run(code)
        proof=dict(script=digest(code.encode()),receipt=digest(out),diagnostic=digest(err),
                   interpreter=INTERPRETER_SHA,mode="group",state=state,fuel=fuel)
        bills.append(proof)
        observations=None
        if state=="ran":
            try:
                payload=json.loads(out)
                require(len(payload)==len(positions),"Incomplete batch")
                observations=[]
                for pos,values in zip(positions,payload,strict=True):
                    require(len(values)==len(prepared[pos][2]),"Incomplete run")
                    row=[]
                    for ok,v,_,_ in values:
                        require(type(ok)is bool,"Unexpected answer")
                        row.append(dict(ran=ok,value=sample(v)if ok else None,
                            error=None if ok else str(v)[:60],lines={},effort=0))
                    observations.append(row)
            except (ValueError,TypeError,IndexError,OverflowError,RecursionError):
                observations=None
                proof["state"]="unreadable"
        if observations is None and len(positions)>1:
            mid=len(positions)//2
            invoke(positions[:mid])
            invoke(positions[mid:])
            return
        for offset,p in enumerate(positions):
            source,name,inputs=prepared[p]
            tag=digest(source.encode())
            origin=dict(proof,slot=offset,target=name,inputs=key(inputs),executed=tag)
            answers[p]=Batch(tag,name,inputs,observations[offset]if observations else [],origin)
    for i in range(0,len(tasks),size):
        invoke(list(range(i,min(i+size,len(tasks)))))
    return answers,dict(fuel=sum(b["fuel"]for b in bills),batches=len(bills),receipt=key(bills),
               functions=len(tasks),unknown=sum(not b.results for b in answers))

