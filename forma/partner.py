"""A bounded work session. When blocked, inspect a local mechanism or change the search.

No episode supplies its own release. The last review binds the original
project, the actual proposal and fresh results together. A contradiction
keeps the proposed edit out of the final preview and procedural memory.
"""
from __future__ import annotations

from dataclasses import replace
import time

from . import lab,life,agenda
from .agency import Character,Experience,goal
from .concepts import same
from .contracts import Collection
from .linked import link
from .effects import changes,impact
from .engine import Outcome,Settings
from .intent import documented_examples
from .paths import canonical,digest,key,require
from .project import Project
from .service import select
from .sweep import SearchLimits
from .survey import Readings
from .world import Scene


def offer(result):
    return result.brief["decision"].get("chosen")


def roles(result):
    chosen=offer(result)
    if not chosen:return []
    values=chosen["targets"]if "targets"in chosen else [chosen]
    return [(v["path"],v["name"])for v in values]


def reconsideration(goals,missing,first,settings,*,limit,protected):
    """Diagnose missing evidence separately from failure to express a supported behavior."""
    d=first.brief["decision"]
    active=[g for g in goals if g.path not in protected]
    valid=not (missing or offer(first)or d.get("pending"))and bool(active)
    if first.brief.get("study")=="repair":
        retry=valid and not settings.discover
        return dict(study=0,diagnose=retry,split=False,patterns="off",
                    reason="Inspect intermediate values of the failing implementation"if retry else "No additional repair route")
    eligible=[g for g in active if any(all(type(row[k])is list and
                all(type(v)is int for v in row[k])and type(y)is int for row,y in g.examples)for k in range(len(g.names)))]
    split=valid and settings.decompose=="off" and settings.budget>=48 and any(len(g.examples)>=4 for g in active)
    study=limit if valid and eligible else 0
    mode="off"
    if valid and settings.patterns=="auto"and settings.extended and settings.method=="shared"and settings.budget>=48:
        mode="effects"if min(len(g.examples)for g in active)>=4 else "types"
    return dict(study=study,diagnose=False,split=split,patterns=mode,
          reason="Test a locally observed sequence before trying a new readout"if study else
                 "Combine previously measured behaviors"if mode!="off"else
                 "Seek separate explanations for different observed cases"if split else "No usable additional observations")


def reconstruct(project,result,protected):
    choice=offer(result)
    expected=choice.get("revision")or choice.get("version")
    updates=[]
    targets={p for p,n in roles(result)}
    for k,data in result.files.items():
        if not k.startswith("preview/"):continue
        path=k[len("preview/"):]
        require(path in targets and path not in protected,"Preview changed another target")
        updates.append((path,project.manifest.get(path),data.decode("utf-8")))
    branch=project.imagine(project.revision,updates)
    require(expected==branch.revision and all(branch.manifest[p]==project.manifest[p]for p in protected),
              "Stale proposal or protected file")
    patch=changes(project,branch)
    require(result.files.get("proposal.patch")==patch.encode(),"Different printed patch")
    return branch


def nearby(project,branch,targets,representations=None):
    """Compare only changed executable slices and the checks that could depend on them."""
    old,new=Collection(project),Collection(branch)
    missing=sorted(old.contracts.keys()-new.contracts.keys())
    touched={j for j,t in new.contracts.items()
              if j not in old.contracts or t.claim!=old.contracts[j].claim}
    touched.update(key([p,n])for p,n in targets if key([p,n])in new.contracts)
    bound=len(touched)<=128
    chosen=sorted(touched)[:128]
    before=Readings().scan(old,select=set(chosen),force=chosen)
    after=Readings().scan(new,select=set(chosen),force=chosen)
    observations=[]
    for j in chosen:
        previous=before.records.get(j,{})
        original=old.contracts.get(j)
        current=after.records[j]
        unchanged=not original or original.requirement==new.contracts[j].requirement
        observations.append(dict(subject=j,previous=previous.get("state"),now=current["state"],
                definition=current["source"],unchanged=unchanged,claims=new.contracts[j].claim,
                requirement=new.contracts[j].requirement,evidence=key(current)))
    effects=impact(project,branch,set(targets),limit=512,emitted=representations)
    failed=bool(effects["regressions"]or effects["lost"]or effects["after"]["failed"])
    complete=bound and not missing and not effects["after"]["cap"]and not effects["before"]["cap"]
    checks=all(v["unchanged"]and v["now"]=="agree"for v in observations)
    return dict(agrees=complete and not failed and checks,changed=len(touched),missing=missing,
             bounded=bound,earlier=before.records,after=after.records,effects=effects["after"],claims=observations,
             coverage="isolated functions and tracked callers only")


def independent(project,branch,result,goals):
    """Reconstruct and run the actual emitted functions on original calls and named documentation."""
    addresses=roles(result)
    documents=documented_examples(project,{n for p,n in addresses})
    checks=[]
    conflicts=[]
    count=0
    actual=[]
    for g in goals:
        unit=link(branch,g.path,g.name)
        rows=[a for a,_ in g.examples]
        examples=documents.get(g.name,[])
        require(len(examples)<=128,"Too many document assertions")
        claims=[*rows,*[r["arguments"]for r in examples]]
        (measurement,),cost=lab.execute([unit.source],g.name,claims,mode="exact")
        require(measurement.source==unit.identity and measurement.origin["mode"]=="exact"and
                   key(measurement.calls)==key(claims),"Wrong checking environment")
        responses=measurement.results
        correct=len(responses)==len(claims)and all(
              responses[j]["ran"]and same(responses[j]["value"],y)for j,(_,y)in enumerate(g.examples))
        current=[]
        for j,r in enumerate(examples,len(rows)):
            v=responses[j]if j<len(responses)else None
            matched=bool(v and v["ran"]and same(v["value"],r["statement"]))
            outcome=dict(name=g.name,path=g.path,location=r["path"],line=r["line"],arguments=r["arguments"],
                         source=r["source"],written=r["statement"],observed=v["value"]if v and v["ran"]else None,
                         confirmed=matched,authority=None)
            current.append(outcome)
            if not matched:conflicts.append(outcome)
        actual.append((g.path,g.name))
        count+=len(rows)
        checks.append(dict(name=g.name,path=g.path,owned=g.identity,n=len(rows),satisfied=correct,
                   source=unit.identity,bindings=unit.bindings,files=unit.sources,environment=unit.semantics,
                   reading=measurement.summary(),documents=current,budget=cost))
    require(addresses and set(addresses)<=set(actual),"No independently mapped goal")
    return dict(original=count,all_passed=bool(checks)and all(v["satisfied"]for v in checks),
               verified=checks,conflicts=conflicts,documents=sum(len(t["documents"])for t in checks))

def pursue(agent,h,project,brief,settings=Settings(),*,names=(),supplied=(),focus=0,protected=(),person="owner",
           direction=None,rescan=None,force=False,repair_budget=64,study_limit=2,reflect=3):
    """One task, a bounded search for better evidence, then a separate review."""
    require(not force and type(study_limit)is int and 0<=study_limit<=12 and 1<=reflect<=32,
                 "Invalid study bounds")
    settings.validate()
    start=time.monotonic()
    p=project.name
    original=h.tip
    from . import inversion
    from .python_edge import needs_binding
    inferred=inversion.infer(project,brief,protected)if settings.from_callers else None
    baseline=h.recall(p,"procedure",[])
    accepted=baseline
    trail=[]
    stages=[]
    def active():
        return (not rescan or rescan().revision==project.revision)
    def remaining():
        if not settings.deadline_ms:return None
        return settings.deadline_ms-int((time.monotonic()-start)*1000)
    def live():
        rest=remaining()
        return active()and (rest is None or rest>0)
    def save(label,trial):
        receipt=h.confirm(trial)
        require(receipt["project"]==p and receipt["revision"]==project.revision,"Outside task")
        trial_info=trial.brief
        state=trial_info["decision"]
        stages.append(trial)
        trail.append(dict(stage=label,status=state.get("status",state.get("reason","review")),
                    reasons=state.get("reasons",[]),verified=receipt,elapsed=trial.times["total"],
                    coverage=trial_info.get("counts"),work=trial_info.get("totals"),learning=trial_info.get("learning"),
                    signals=h.recall(p,"signals",{}).get("values",{})))
        return trial
    def attempt(label,adapted):
        return save(label,agent.work(h,project,brief,adapted,names=names,supplied=supplied,
                focus=focus,protected=protected,person=person,direction=direction,rescan=rescan,repair_budget=repair_budget,
                inferred=inferred))
    options,missing=select(project,brief,names,supplied,settings.documents,allow_new=settings.new,inferred=inferred)
    trial=attempt("first",settings)
    route=reconsideration(options,missing,trial,settings,limit=study_limit,protected=protected)
    acquired=0
    if live()and route["study"] and not settings.deadline_ms:
        lesson=save("inspect",agent.sweep(h,project,limits=SearchLimits(parallel=1,checks_only=True,
                 study=route["study"]),protected=protected,person=person,rescan=rescan))
        acquired=lesson.brief["learning"]["retained"]
        if acquired:accepted=h.recall(p,"procedure",[])
    if live()and (acquired or route["split"]or route["diagnose"]or route["patterns"]!="off"):
        next_settings=replace(settings,discover=settings.discover or route["diagnose"],
                  patterns=route["patterns"]if settings.patterns=="auto"else settings.patterns,
                  # Preserve the first full revision budget. Try remembered competitors
                  # only when that attempt returned no eligible proposal.
                  reopen=True,decompose="ordered"if route["split"]else settings.decompose,
                  deadline_ms=remaining(),practice=None)
        trial=attempt("reconsider",next_settings)
    candidate=offer(trial)
    action=trial.brief["decision"]
    analysis=None
    if live()and candidate:
        analysis=save("reflect",life.rethink(h,project,agent,limit=reflect))
    detail={}
    disagreements=[]
    conflict=[]
    error=None
    intended=roles(trial)
    branch=None
    if candidate and live():
        try:
            branch=reconstruct(project,trial,protected)
            detail=independent(project,branch,trial,options)
            if inferred is not None:
                inferred.validate(project,brief)
                recomputed=inversion.infer(project,brief,protected)
                require(recomputed and recomputed.receipt==inferred.receipt,"The caller requirements changed")
                detail["outer"]=inversion.actual(branch,inferred)
            conflict=detail["conflicts"]
            from .concepts import Term
            represented={}
            for t in candidate.get("targets",[]):
                relation=Term.read(t["relation"])
                if needs_binding(relation):
                    represented[(t["path"],t["name"])]=relation
            detail["collateral"]=nearby(project,branch,intended,represented)
        except (ValueError,TypeError,SyntaxError,KeyError,IndexError,RecursionError,OverflowError)as exc:
            error=type(exc).__name__+": "+str(exc)[:180]
    if detail.get("all_passed")and live():
        from . import challenge
        disagreements=challenge.look(h,trial,options,experimental=settings.experimental_signals)
    for t,step in zip(stages,trail,strict=True):
        require(key(h.confirm(t))==key(step["verified"]),"Earlier evidence no longer on the active path")
    current=active()
    time_ok=remaining()is None or remaining()>0
    supported=bool(candidate)and time_ok and current
    checks=[
        ("original project still current",current),
        ("within time budget",time_ok),
        ("candidate accepted by the earlier checks",bool(candidate)),
        ("all target roles independently mapped",bool(options)and not missing),
        ("the same patch reconstitutes the checked snapshot",bool(branch)),
        ("fresh execution agrees on all mapped calls",detail.get("all_passed")),
        ("original caller results independently reproduced",inferred is None or
                 detail.get("outer",{}).get("confirmed")),
        ("no regression in tracked callers or neighboring obligations",detail.get("collateral",{}).get("agrees")),
        ("no contradicting document found",not conflict and analysis.brief["counts"]["contradictions"]==0
                  if analysis and detail else None),
        ("review complete",error is None and supported)
    ]
    hard=dict(initial=original,request=key(brief),person=key(person),goal=[t.identity for t in options],
        unresolved=missing,source=project.revision,outputs=[r["verified"]for r in trail],
        derived=inferred.brief()if inferred else None,protected=list(protected),work="independent release of a local preview",permission=None)
    review=h.begin(p,project.revision,brief,agent.mind.identity,hard,
                   dict(study=study_limit,reflection=reflect,proposal=settings.budget,rounds=2))
    def write(stage,payload,**kwargs):h.step(h.tip,stage,payload,**kwargs)
    scene=Scene(review,p,project.revision,agent.mind.identity)
    base=scene.relate("project under review","source",project.summary())
    prior=scene.relate("earlier experiments","recollection",hard["outputs"],dict(base=base))
    request=scene.relate("requested effects","intent",dict(original=key(brief),protected=list(protected),
                   unbound=missing),dict(source=base))
    write("observe",dict(snapshot=project.summary(),lineage=hard["outputs"]))
    write("interpret",dict(goal=hard["goal"],question=brief,unknown=missing))
    write("focus",dict(targets=intended,route=route))
    proposal=scene.relate("joint decision","hypothesis",dict(proposed=key(candidate)),dict(origin=prior,goal=request))
    scene.matter(proposal,[(n,True)for n,v in checks])
    write("imagine",dict(route=route,proposed=candidate,isolated=True))
    files={"timeline.json":canonical(trail),"recheck.json":canonical(detail)}
    if disagreements:
        files["doubt.json"]=canonical(disagreements)
        for report in disagreements:
            scene.relate("forecast of a possible failure","prediction",
                         dict(report=report,evidence=digest(files["doubt.json"])),dict(source=proposal))
    if inferred:
        files["requirements.json"]=canonical(inferred.system)
        scene.relate("deductions from caller tests","prediction",dict(**inferred.brief(),
            file=digest(files["requirements.json"])),dict(source=base,goal=request))
    details=dict(trial=h.confirm(trial),fresh=digest(files["recheck.json"]),issues=error)
    for name,value in checks:
        scene.measure(proposal,name,value,"independent project review",details)
    verdict=scene.assess(proposal)
    ok=verdict["satisfied"]
    write("check",dict(conditions=checks,trial=details,admission=verdict))
    problems=list(action.get("reasons",[]))
    if error:problems.append(error)
    if inferred and not ok:
        n=len(inferred.system["calls"])-len(inferred.system["forced"])
        if inferred.system["status"]=="ambiguous":
            problems.append(f"Caller examples leave {n} local results undetermined.")
        elif inferred.system["status"]!="complete":
            problems.append("Caller evidence could not support a change. "+inferred.system["status"].capitalize()+".")
    if not current:problems.append("The source changed during this attempt")
    if not time_ok:problems.append("The review ran out of time")
    if candidate and not ok:
        problems.extend("Could not verify that "+n[0].lower()+n[1:]for n,v in checks if v is not True)
    if conflict:
        for record in conflict[:4]:
            problems.append(f"{record['location']} line {record['line']} gives {record['written']!r} for "
                 f"{record['name']}({', '.join(map(repr,record['arguments']))}). The preview returned {record['observed']!r}.")
    passed_status="unchanged"if branch and branch.revision==project.revision else "checked preview"
    label=passed_status if ok else "review needed"if conflict else "hold"
    decision=dict(status=label,chosen=candidate if ok else None,earlier=key(candidate)if candidate else None,
             recommendation=action.get("recommendation")if ok else None,disagreement=action.get("disagreement",False),
             directed=bool(direction),expiry=review,reasons=list(dict.fromkeys(problems)),conflicts=conflict,
             authorization=None,external_changes=0,prose="unverified",general_correctness="unknown")
    end=scene.relate("final recommendation","choice",decision,dict(candidate=proposal))
    write("decide",decision)
    if ok:
        for path,body in trial.files.items():
            if path!="world.json":files[path]=body
        files["inverse.patch"]=changes(branch,project).encode()
    versions={k:digest(v)for k,v in files.items()}
    write("render",dict(outputs=versions,committed=False),blobs=list(files.values()))
    kept=h.recall(p,"procedure",[])if ok else accepted if current else baseline
    write("remember",dict(promoted=bool(ok),hypotheses=len(kept),authority=None),memory=dict(procedure=kept))
    questions=h.recall(p,"prospective",[])
    prior_entries=h.recall(p,"episodes",[])
    context=prior_entries[-1].get("context")if prior_entries else None
    prompts=[]
    if context:
        character=Character(h.recall(p,"signals"))
        additions=[]
        if ok:
            for report in disagreements:
                probe=report["question"]
                if not probe or not probe["comparable"]:continue
                uncertainty=(report["extrapolation"]if settings.experimental_signals else
                              min(1.,2.*probe["dissent"]/probe["models"]))
                additions.append(goal(f"What should {report['name']} return on {probe['arguments']!r}?",
                          "Two locally supported behaviors disagree on this simulated input.",
                          context["episode"],uncertainty,impact=.8))
        if conflict:
            r=conflict[0]
            text=f"Which result is intended for {r['name']}({', '.join(map(repr,r['arguments']))})?"
            additions.append(goal(text,"Request and project example disagree",context["episode"],1.,surprise=1.))
        update=agenda.update(character,context,questions,additions)
        prompts=update.focus
        write("reflect",dict(next=prompts[:3],action=end),memory=dict(prospective=update.queue))
    else:write("reflect",dict(next=[],action=end))
    data=scene.publish()
    Scene.verify(data)
    files["world.json"]=canonical(data)
    versions["world.json"]=digest(files["world.json"])
    write("finish",dict(external_changes=0,status=label,artifacts=versions),blobs=[files["world.json"]])
    ms=round(1000*(time.monotonic()-start),3)
    result=Outcome(dict(study="partner",source=project.summary(),episode=review,brief=brief,identity=person,
              model=agent.mind.identity,checkpoint=h.tip,decision=decision,artifacts=versions,attempts=trail,
              conditions=checks,review=details,learning=acquired if current else 0,
              route=route,original=original,goals=len(options),derived=hard["derived"],
              alternatives=[dict(name=q["name"],**q["question"])for q in disagreements if q["question"]]if ok else [],observations=detail.get("original",0),
              documents=detail.get("documents",0),forecast=dict(priority=prompts[:3])),
              [e for e in h.events if e.get("episode")==review],files,dict(total=ms))
    h.confirm(result)
    return result
