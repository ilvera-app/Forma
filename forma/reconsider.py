"""Let observations inside a failed attempt reopen its proposal space."""
from __future__ import annotations

import ast
from dataclasses import replace
import time

from . import lab,repair,invent
from .amend import Program
from .paths import key,sha,require,digest
from .instrument import FAILURES


def revision():
    from . import instrument
    return key([sha(invent.__file__),sha(instrument.__file__),sha(__file__)])


def reopen(result,mind,*,requirements=(),bindings=(),preserve=None,deadline=None):
    """Additional explicitly bounded effort, only when the earlier search failed."""
    require(not result.statistics.get("exact_types"),"This project boundary uses JSON observations")
    if result.selection() or result.original["reason"] or (
            deadline is not None and time.perf_counter()>=deadline):return result
    readings=result.original["raw"]
    if len(readings["observed"])!=len(result.inputs) or any(row["error"]in
             {"MemoryError","NameError","ImportError","ModuleNotFoundError","RecursionError","NotImplementedError"}
             for row in readings["observed"]):return result
    rows=list(zip(result.inputs,result.expected,strict=True))
    start=time.perf_counter()
    note=dict(source=revision(),basis=mind.identity,earlier=result.decisions["full"].copy(),permission=None)
    result.statistics["renewed"]=note
    try:
        extra,replies=invent.inspect(result.source,result.target,rows,mind=mind,prior=readings,
                                    requirements=requirements,bindings=bindings,preserve=preserve)
        note.update(investigation=extra)
        result.statistics["cpu_fuel"]+=extra["costs"].get("fuel",0)+extra["observed"].get("cost",0)
        if not replies or (deadline and time.perf_counter()>=deadline):return result
        ordered=[k for k in extra["methods"]["shared"] if k in replies]
        program=Program(result.source,result.target)
        by_location={(program.start(n),program.stop(n)):n for n in program.nodes if
                 isinstance(n,ast.expr) and hasattr(n,"lineno") and n.end_lineno is not None}
        actions=[]
        revised=[]
        for tag in ordered:
            edit,text,model=replies[tag]
            require(tag==digest(text.encode()) and edit.apply(result.source)==text and
                    edit.reverse().apply(text)==result.source,"Inconsistent expression realization")
            node=by_location[edit.start,edit.end]
            actions.append(replace(edit,node=node))
            revised.append(text)
        parameters=repair.credibility(program,actions,result.original["coverage"],repair.teacher())
        # A separate, probe-free observation ties the newly emitted bytes to this exact inquiry.
        checks,cost=lab.execute(revised,result.target,result.inputs,mode="exact",size=8)
        note["confirmation"]=cost
        result.statistics["cpu_fuel"]+=cost["fuel"]
        if deadline and time.perf_counter()>=deadline:return result
        admitted=[]
        for h,a,text,ratings,raw in zip(ordered,actions,revised,parameters,checks,strict=True):
            require(raw.source==h and raw.calls==result.inputs,"Unexpected observation")
            if not raw.matched(result.expected):
                note["conflict"]=True
                return result
            score,suspicion,vector,seen=ratings
            constraints=replies[h][2]["conditions"]
            option=repair.Proposal(a,text,score,suspicion,vector,constraints,seen)
            admitted.append((option,raw))
        if not admitted:return result
        retained=result.schedules["full"]
        names=[]
        for item,record in admitted:
            if item.id not in retained:retained.append(item.id)
            result.catalog[item.id]=item
            result.final[item.id]=record
            names.append(item.id)
        chosen=admitted[0][0]
        note.update(included=names,rechecked=len(admitted))
        result.decisions["full"].update(proposal=chosen.id,verified=names,
                passes=len(names),exact=repair.approved(chosen.source),decided=True,
                reason="Observed a possible internal change and rechecked the emitted source")
        result.statistics["reenacted"]=len(extra["methods"]["shared"])
        result.statistics["renewed_admitted"]=len(names)
    except FAILURES as err:
        note.update(unavailable=type(err).__name__+" "+str(err)[:160])
    finally:
        cost=round(1000*(time.perf_counter()-start),3)
        result.times["reconsider"]=cost
        result.times["total"]+=cost
    return result


def observe_relation(text,target,rows,observation,study,episode,person):
    """Reuse a measured intermediate relationship. No forced value or raw identifier leaves the project."""
    from .instrument import Observer
    from .concepts import Term,execute,same,arg,literal
    from .imagine import Situation
    from .python_edge import render
    from .transfer import record
    version=digest(text.encode())
    report=dict(skill=None,episode=episode,confirmed=None,permission=None)
    plan=study.get("investigation",{}).get("options",{}).get(version)
    if not plan:return report
    try:
        require(observation["producer"]["mode"]=="exact"and observation["source"]==version and
                observation["target"]==target and observation["input"]==key([args for args,y in rows]),
                "Mismatched final observation")
        relation=Term.read(plan["relation"])
        roles=plan["roles"]
        require(relation.uses and relation.args and relation.uses<=set(range(len(roles))) and
                render(relation,roles)==plan["change"]["new"],"Unbound expression")
        index=plan["state"]["site"]
        observer=Observer(text,target,rows,False)
        require(not observer.original(observation["observed"]),"Changed measured behavior")
        site=observer.sites[index]
        require(site.role==plan["state"]["role"] and
                ast.dump(ast.parse(site.original,mode="eval"))==ast.dump(ast.parse(
                    plan["change"]["new"],mode="eval")),"Different local expression")
        slots=sorted(relation.uses)
        # Discard unused participants before trying the relation in a new setting.
        compact=relation.substitute([arg(slots.index(j))if j in slots else literal(0) for j in range(len(roles))])
        events=[e for t in observer.traces for e in t.events.get(index,())]
        lessons=[([environment[roles[j]]for j in slots],observed)for observed,environment in events]
        require(len({key(x)for x,y in lessons})>=3 and len({key(y) for x,y in lessons})>=2,
                "Not enough distinct support")
        situation=Situation(lessons)
        result=execute(compact,situation.rows)
        require(result and all(same(v,y)for v,y in zip(result,situation.target,strict=True)),
                "Expression is not reproducible")
        link=dict(episode=episode,version=version,first=plan["state"]["span"],place=index,
                  observation=key(observation),basis=study["basis"],sensor=observer.receipt(),
                  verified=key(lessons),states=len(lessons),permission=None)
        require(not link["sensor"]["changes"],"Only unaltered runs can supply a transferable observation")
        skill=record(situation,compact,episode,"observed local role in checked preview")
        skill.update(person=key(person),source=version,confirmation=key(link))
        report.update(skill=skill,confirmed=link)
    except FAILURES as err:
        report["unknown"]=type(err).__name__+" "+str(err)[:160]
    return report


def retain(previous,entries):
    active=list(previous)
    for result in entries:
        item=result.get("skill")
        if not item:continue
        require(item["authority"]is None and item["confirmation"]==key(result["confirmed"]),
                "Missing local observation")
        active=[v for v in active if v.get("confirmation")!=item["confirmation"]]+[item]
    return active[-80:]
