"""Choose and test a change in a pre-existing control/data-flow graph.

The teacher used the ranking objective in learn.py. The scorer sees only
anonymized expression structure. The runtime sees exactly the input calls
provided to the decision. No candidate can supply its own grading evidence.
"""
from __future__ import annotations

from collections import Counter
import ast
from dataclasses import dataclass
import itertools
from functools import lru_cache,partial
import random
import time

import numpy as np

from . import lab,intervention
from .amend import Program,validate
from .history import History
from .joint import Joint
from .mind import Mind,sigmoid
from .paths import MODELS,key,require,digest,canonical,sha,read
from .perception import Population
from .requirements import examine,obligations,read_limits
from .taste import text_style,fit_hint

STRATEGIES=("full","learned_trace","learned","structural_trace","structural","random")

SUPPORTED=STRATEGIES+intervention.EXTENDED


def approved(raw):
    require(len(raw)<=64000,"Program outside runnable scope")
    return digest(raw.encode())


def observations(rows):
    calls=[]
    expected=[]
    seen={}
    for args,y in rows:
        a=lab.sample(args)
        expected_value=lab.sample(y)
        require(type(a)is list,"Arguments must be an ordered list")
        label=key(a)
        require(label not in seen or lab.equal(seen[label],expected_value),"Opposing measurements")
        if label not in seen:
            calls.append(a)
            expected.append(expected_value)
            seen[label]=expected_value
    require(0<len(calls)<=128 and len(canonical([calls,expected]))<=200000,"Outside test budget")
    return calls,expected


@dataclass
class Proposal:
    action:object
    source:str
    prior:float
    suspicion:float
    coordinates:np.ndarray
    constraints:dict
    reached:bool
    extended:object=None

    @property
    def id(self):return self.action.identity

    def evidence(self):
        status=dict(**self.action.brief(),source=approved(self.source),prior=self.prior,
             suspicion=self.suspicion,observed_line=self.reached,requirements=self.constraints)
        if self.extended:status["intervention"]=self.extended.__dict__
        return status

    def number(self,method):
        if self.extended and method in intervention.EXTENDED:
            return self.extended.rank(method,self.suspicion,self.action.cost)
        local=-self.action.cost
        if method=="structural":return local
        if method=="structural_trace":return local+2.6*self.suspicion
        learned=1.15*self.prior+.66*local
        if method=="learned":return learned
        return learned+2.6*self.suspicion


def credibility(program,changes,profile,brain,estimate=None):
    if estimate is None:estimate=brain.read("repair",program.matrix(changes))
    p=estimate.logits
    baseline=float(np.median(p))
    scale=max(1.,float(np.percentile(abs(p-baseline),75)))
    quality=(p-baseline)/scale
    result=[]
    for i,c in enumerate(changes):
        node=c.node
        while node is not None and not isinstance(node,ast.stmt):
            node=program.parent.get(node)
        line=c.line if c.line in profile["lines"]else getattr(node,"lineno",c.line)
        evidence=profile["lines"].get(line)
        leverage=evidence["suspicion"]if evidence else 0.
        result.append((float(np.clip(quality[i],-4.,4.)),float(leverage),estimate.latent[i],bool(evidence)))
    return result


@lru_cache(maxsize=1)
def teacher():
    node=MODELS/"denoise.npz"
    learner=Mind(node)
    params=read(node.with_suffix(".json"))
    require(learner.identity==params["weights"],"Different repair model")
    return learner


def operations(program):
    """Make the same built-in relations available inside ordinary control flow."""
    from .python_edge import CALL,METHOD
    from .concepts import OPS
    for node in program.nodes:
        if not isinstance(node,ast.Call)or node.keywords:continue
        fn=node.func
        if isinstance(fn,ast.Name):
            names=CALL
            arity=len(node.args)
            before=fn.id
        elif isinstance(fn,ast.Attribute):
            names=METHOD
            arity=len(node.args)+1
            before=fn.attr
        else:
            continue
        if before not in names.values()or before in program.bindings:continue
        for op,name in names.items():
            if op not in OPS or OPS[op].arity!=arity or name in program.bindings:continue
            end=program.stop(fn)
            program.add(fn,name,"name",.68,span=(end-len(before.encode()),end))


def bindings_from_values(program):
    # A value which happens to be constant in the examples may depend on an input.
    # Bind an observed constant to a local participant as an additional hypothesis.
    for node in program.nodes:
        if isinstance(node,ast.Constant) and type(node.value) in (bool,int,float) and (
                isinstance(program.parent.get(node),(ast.Return,ast.Assign,ast.AugAssign,ast.BinOp,ast.Compare,
                                                     ast.Call,ast.Subscript,ast.Slice))):
            for name in program.neighborhood(node):
                program.add(node,name,"result",.96)


def propose(source,target,steps,learner,*,requirements=(),bindings=(),maximum=64,
            methods=("full",),preserve=None,limit=2500,shared_ops=False,learn_changes=False):
    program=Program(source,target)
    catalog=program.enumerate(limit=limit)
    if shared_ops:operations(program)
    bindings_from_values(program)
    catalog=program.actions[:limit]
    stats=dict(offered=len(catalog),materialized=0,compiler_rejections=0,semantic_rejections=0,
               duplicate=0)
    ratings=credibility(program,catalog,steps,learner) if catalog else []
    first=len(catalog)
    extended=None
    if learn_changes or any(m in intervention.EXTENDED for m in methods):
        require(learner.identity==teacher().identity,"Human policy requires its fitted predecessor")
        program.actions=list(catalog)
        boundary,extended,ref=intervention.rank(program,learner)
        require(boundary==first,"Lost original actions")
        catalog=program.actions
        if len(catalog)>first:ratings.extend(credibility(program,catalog,steps,learner,ref)[first:])
        stats.update(original=first,offered=len(catalog),experience=intervention.identity(),
                     selected_policy="changes" if learn_changes else "earlier")
    if not catalog:return {},{k:[]for k in methods},stats
    all_items=[Proposal(c,None,p,s,x,{},hit,extended[i]if extended else None)
               for i,(c,(p,s,x,hit))in enumerate(zip(catalog,ratings,strict=True))]
    schedules={}
    versions={}
    invalid=set()
    seen={}
    for method in methods:
        ranking="changes_trace"if method=="full" and learn_changes else method
        options=list(all_items) if ranking in intervention.EXTENDED else all_items[:first]
        if ranking in ("random","uniform"):random.Random(int(key([approved(source),"edits"])[:8],16)).shuffle(options)
        else:options.sort(key=lambda c:(-c.number(ranking),c.action.start,c.action.end,c.id))
        keep=[]
        for item in options:
            if len(keep)>=maximum:break
            if item.id in invalid:continue
            if item.id not in versions:
                try:
                    candidate=validate(source,item.action)
                    tree=lab.limits(candidate,target)
                    selected=next(f for f in tree.body if isinstance(f,ast.FunctionDef)and f.name==target)
                except (ValueError,TypeError,SyntaxError,RecursionError,OverflowError):
                    invalid.add(item.id)
                    stats["compiler_rejections"]+=1
                    continue
                tag=approved(candidate)
                if tag in seen:
                    # An identical resulting file is a single alternative.
                    item=versions[seen[tag]]
                    stats["duplicate"]+=1
                else:
                    if preserve and not preserve(item.action):
                        invalid.add(item.id)
                        stats["semantic_rejections"]+=1
                        continue
                    method_claim=examine(ast.unparse(selected),requirements,bindings)
                    if not method_claim["permitted"]:
                        invalid.add(item.id)
                        stats["semantic_rejections"]+=1
                        continue
                    item.constraints=method_claim
                    item.source=candidate
                    versions[item.id]=item
                    seen[tag]=item.id
                    stats["materialized"]+=1
            if item.id not in keep:keep.append(item.id)
        schedules[method]=keep
    return versions,schedules,stats


def taste(versions,active,request,reference,mind,panel,scope,memory):
    if not active:return {},{}
    programs=[versions[tag].source for tag in active]
    views=panel.traits([t.encode()for t in programs])
    hints=[fit_hint(request,t,reference)for t in programs]
    ratings=panel.assess(mind,[text_style(s)for s in programs],hints,scope,memory,traits=views)
    scores={tag:float(score)for tag,score in zip(active,ratings["estimate"],strict=True)}
    return scores,ratings


def perturb(inputs,limit=24):
    """Vary a participant or its position. Never generate an expected result."""
    from .reason import nearby
    seen={key(x)for x in inputs}
    for j in range(10):
        for row in inputs:
            for i,element in enumerate(row):
                updates=list(nearby(element))
                if type(element) is list and element:
                    updates.extend([element[1:]+element[:1],element[1:]+element[1:]])
                if j>=len(updates):continue
                candidate=row[:i]+[updates[j]]+row[i+1:]
                if key(candidate)in seen:continue
                try:
                    sample=lab.sample(candidate)
                    if len(canonical(sample))>8000:continue
                except ValueError:continue
                yield sample
                seen.add(key(sample))
                limit-=1
                if limit<=0:return


@dataclass
class Inquiry:
    source:str
    target:str
    inputs:list
    expected:list
    original:dict
    catalog:dict
    schedules:dict
    statistics:dict
    probes:dict
    final:dict
    views:dict
    decisions:dict
    times:dict

    def selection(self,method="full"):
        candidate=self.decisions[method]["proposal"]
        return self.catalog.get(candidate)

    def distinguish(self,method="full",maximum=6):
        """A difference between hypothetical programs cannot verify a requested output."""
        require(not self.statistics.get("exact_types"),"A typed intervention needs an explicit new call")
        active=self.decisions[method]["verified"][:maximum]
        inputs=list(perturb(self.inputs))
        if len(active)<2 or not inputs:
            return dict(available=len(active),disagreement=None,expected=None,checked=0)
        versions=[self.catalog[k].source for k in active]
        observed,cost=lab.execute(versions,self.target,inputs,mode="limited",maximum=1000)
        best=None
        for j,row in enumerate(inputs):
            replies={}
            for k,log in zip(active,observed,strict=True):
                if j<len(log.results)and log.results[j]["ran"]:
                    replies[k]=log.results[j]["value"]
            values=Counter(key(v)for v in replies.values())
            if len(values)<2 or active[0]not in replies:continue
            gain=len(replies)**2-sum(v*v for v in values.values())
            if best is None or gain>best["separation"]:
                best=dict(input=row,alternatives=replies,separation=gain)
        return dict(available=len(active),disagreement=best,expected=None,checked=len(inputs),
                    origin="counterfactual effects only",effort=cost,
                    evidence=[o.summary()for o in observed])

    def summary(self):
        return dict(input=approved(self.source),target=self.target,cases=key([self.inputs,self.expected]),
             baseline=self.original,cost=self.statistics,
             choices=self.decisions,order=self.schedules,scores=self.views.get("estimate",[]),
             options={i:v.evidence()for i,v in self.catalog.items()},
             discovery={k:v.summary()for k,v in self.probes.items()},
             confirmed={k:v.summary()for k,v in self.final.items()})



def investigate(source,target,rows,*,request="Repair the reported behavior.",budget=64,methods=("full",),
                mind=None,panel=None,learner=None,scope="fresh",memory=None,requirements=(),bindings=(),
                preserve=None,deadline=None,shared_ops=False,learn_changes=False,exact_types=False):
    """The curriculum may inform a prior. Only new measurements can justify a new edit."""
    require(0<budget<=160 and all(k in SUPPORTED for k in methods),"Repair search budget")
    run=partial(lab.execute,exact_types=exact_types)
    started=mark=time.perf_counter()
    times={}
    def step(k):
        nonlocal mark
        now=time.perf_counter()
        times[k]=round(1000*(now-mark),3)
        mark=now
    def in_time():return not deadline or time.perf_counter()<deadline
    signals=learner or teacher()
    mind=mind or Joint()
    panel=panel or Population("code")
    original=approved(source)
    calls,expected=observations(rows)
    lab.limits(source,target)
    (trace,),explored=run([source],target,calls,mode="trace",maximum=1800)
    (actual,),measured=run([source],target,calls,mode="exact")
    profile=lab.coverage(trace,expected)
    cause=None
    if actual.matched(expected):
        cause="Original passed all available calls"
    elif not actual.results and actual.origin["state"]!="limit":
        cause="Unable to measure original"
    elif not trace.results and not actual.results:
        cause="Execution budget exhausted before localization"
    original_note=dict(trace=trace.summary(),raw=actual.summary(),coverage=profile,reason=cause,
                  timing_fault=actual.origin["state"]=="limit",verified_output=bool(actual.results))
    step("diagnose")
    items,order,stats=({},{k:[]for k in methods},dict(offered=0,materialized=0))
    if not cause and in_time():
        items,order,stats=propose(source,target,profile,signals,requirements=requirements,bindings=bindings,
                                    maximum=budget,methods=methods,preserve=preserve,shared_ops=shared_ops,
                                    learn_changes=learn_changes)
    step("imagine")
    evidence={}
    correct={}
    explored_candidates=[]
    measured_candidates=[]
    active=[]
    # Failing observations first, retaining the original order of ties.
    indices=sorted(range(len(calls)),key=lambda i:profile["accept"][i])
    queries=[calls[i]for i in indices]
    goals=[expected[i]for i in indices]
    keys=list(items.keys())
    for i in range(0,len(keys),32):
        if not in_time():break
        subset=keys[i:i+32]
        probes,effort=run([items[k].source for k in subset],target,queries,mode="limited",
                                  maximum=1050,expected=goals,size=32)
        explored_candidates.append(effort)
        for tag,r in zip(subset,probes,strict=True):
            evidence[tag]=r
            if r.matched(goals):
                active.append(tag)
    step("probe")
    # A probe timeout is an unknown. Recheck a bounded set whose earlier
    # observed calls all matched, without introducing any new programs.
    deferred=[]
    for tag,r in evidence.items():
        if not r.results or r.results[-1]["error"]!="_Over":continue
        if all(v["ran"] and lab.equal(v["value"],y) for v,y in zip(r.results[:-1],goals)):
            deferred.append(tag)
    retries={m:[k for k in group if k in set(deferred)][:16]for m,group in order.items()}
    if deferred and in_time():
        # A long prefix earns a retry in its own policy, even when controls share the guest.
        pending=list(dict.fromkeys(k for group in retries.values() for k in group))
        late,effort=run([items[k].source for k in pending],target,queries,
                                 mode="limited",maximum=16800,expected=goals,size=4)
        explored_candidates.append(effort)
        for tag,r in zip(pending,late,strict=True):
            evidence[tag]=r
            if r.matched(goals):
                active.append(tag)
    stats.update(longer_probes=len(deferred),longer_cap=16)
    for i in range(0,len(active),16):
        if not in_time():break
        subset=active[i:i+16]
        replies,effort=run([items[k].source for k in subset],target,calls,mode="exact",size=16)
        measured_candidates.append(effort)
        for tag,r in zip(subset,replies,strict=True):
            require(r.source==approved(items[tag].source) and r.calls==calls,"Detached patch")
            correct[tag]=r
    step("check")
    winners=[tag for tag,outcome in correct.items()if outcome.matched(expected)]
    permitted={m:[k for k in group if k in winners and (k not in deferred or k in retries[m])]
               for m,group in order.items()}
    viable=permitted.get("full",[])
    liking,views=taste(items,viable,request,source,mind,panel,scope,memory)if viable else ({},{})
    choices={}
    for method,group in order.items():
        candidates=permitted[method]
        if method=="full":
            which="changes_trace" if learn_changes else "full"
            candidates=sorted(candidates,key=lambda k:-(items[k].number(which)+.32*liking[k]))
        selected=candidates[0]if candidates and in_time()else None
        choices[method]=dict(proposal=selected,verified=candidates,probed=sum(k in evidence for k in group),
                offered=len(group),passes=len(candidates),
                exact=approved(items[selected].source)if selected else None,decided=bool(selected),
                reason="Budget exhausted" if not in_time()else cause or ("Public observations matched"if selected
                              else "No candidate matched all available observations"))
    if exact_types:stats.update(exact_types=True)
    stats.update(before=[explored,measured],ordering=indices,execution=explored_candidates,confirmation=measured_candidates,
                 cpu_fuel=sum(v["fuel"]for v in [explored,measured,*explored_candidates,*measured_candidates]),
                 attempted=len(evidence),publicly_consistent=len(winners),proposer=signals.identity,
                 unknown=sum(not p.results for p in evidence.values()),
                 lost_to_limits=sum(any(v["error"]=="_Over"for v in p.results)for p in evidence.values()),
                 untested=sum(k not in evidence for k in items),opinion=panel.identity,reader=mind.identity)
    step("choose")
    times["total"]=round(1000*(time.perf_counter()-started),3)
    return Inquiry(source,target,calls,expected,original_note,items,order,stats,evidence,correct,
                   views,choices,times)
