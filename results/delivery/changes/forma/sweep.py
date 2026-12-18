"""Find and rehearse repairs without a supplied file, line, test or function.

The operation is explicit. It compares recognized project examples with
observed isolated functions. It grants no power over a live project.
"""
from __future__ import annotations

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from functools import lru_cache
import multiprocessing
import time

from . import lab,repair
from .agency import Character,Experience,goal,calibrate,self_estimate
from .contracts import Collection,EXCEPTIONS,project_function
from .effects import changes,impact
from .engine import Outcome
from .joint import Joint
from .mind import EpisodicView
from .paths import canonical,digest,key,require
from .perception import Population
from .project import Project
from .survey import Readings
from .world import Scene

REQUEST="Find and repair disagreements with existing examples. Preserve all tests and documentation."
DEFAULT=("full",)


@dataclass(frozen=True)
class SearchLimits:
    subjects: int=4
    edits: int=64
    parallel: int=2
    checks_only: bool=False
    methods: tuple=DEFAULT
    learn_changes: bool=False
    discover: bool=False
    fresh: bool=False
    study: int=0

    def validate(self):
        require(type(self.study)is int and 0<=self.study<=12,"State learning budget exceeded")
        require(type(self.subjects)is int and 1<=self.subjects<=128 and type(self.edits)is int
               and 1<=self.edits<=160 and 1<=self.parallel<=6 and bool(self.methods)
               and self.methods[0]=="full" and len(set(self.methods))==len(self.methods)
               and set(self.methods)<=set(repair.SUPPORTED),"Unsupported project budget")
        return self


@lru_cache(maxsize=1)
def readers():
    return Joint(),Population("code")


def attempt(task):
    """No sibling, archive, reference solution, expected edit or future probe enters this worker."""
    address,job,budget,methods,scope,preference,ids,*policy=task
    learned=bool(policy and policy[0])
    discover=bool(len(policy)>1 and policy[1])
    start=time.monotonic()
    mind,panel=readers()
    expected=(mind.identity,panel.identity,repair.teacher().identity)
    if learned or any(m in repair.intervention.EXTENDED for m in methods):
        expected+=repair.intervention.identity(),
    if discover:
        from .reconsider import reopen,revision
        expected+=revision(),
    require(ids==expected,"Different proposal model")
    unit=job.unit
    facts=dict(subject=address,claim=job.claim,source=unit.identity,offer={},error=None)
    try:
        process=repair.investigate(unit.source,unit.name,job.examples,request=REQUEST,budget=budget,
                    mind=mind,panel=panel,scope=scope,memory=preference,methods=methods,preserve=unit.permits,
                    shared_ops=True,learn_changes=learned)
        if discover:reopen(process,mind,preserve=unit.permits)
        require(process.source==unit.source and process.target==unit.name,
                "Decision returned for another definition")
        for method in methods:
            c=process.selection(method)
            if c is None:continue
            observation=process.final[c.id]
            require(observation.source==digest(c.source.encode()) and observation.origin["mode"]=="exact"
                    and observation.matched(process.expected) and
                    key(observation.calls)==key([r for r,y in job.examples]),"Unconfirmed decision")
            a=c.action
            facts["offer"][method]=dict(record=c.evidence(),value=observation.summary(),
                    coordinates=c.coordinates.tolist())
        facts["analysis"]=process.summary()
        if len(process.decisions["full"]["verified"])>1:
            split=process.distinguish(maximum=6)
            facts["counterfactual"]=split.get("disagreement")
    except EXCEPTIONS as err:
        facts.update(offer={},error=type(err).__name__+" "+str(err)[:168])
    facts["seconds"]=round(time.monotonic()-start,5)
    return facts


def operation(job,record):
    """Reconstruct exactly the action that was evaluated at the worker boundary."""
    from .amend import Edit
    i,j=record["byte_range"]
    a=Edit(i,j,record["line"],record["old"],record["new"],record["type"],None,record["risk"])
    require(a.identity==record["id"] and job.unit.permits(a) and
            digest(a.apply(job.unit.source).encode())==record["source"],"Changed proposal")
    return a


def consider(project,inventory,candidates,method,protected):
    changed=[]
    details=[]
    held=[]
    occupied=set()
    for entry in candidates:
        offer=entry["offer"].get(method)
        if not offer:continue
        job=inventory.contracts[entry["subject"]]
        u=job.unit
        if u.path in occupied or u.path in protected:
            held.append(dict(subject=job.address,reason="Overlapping or protected target"))
            continue
        try:
            require(entry["claim"]==job.claim and entry["source"]==u.identity,"Wrong observation owner")
            record=offer["record"]
            a=operation(job,record)
            modified,span=u.replace(project.source(u.path),a)
            hypothetical=project_function(modified,u.path,u.name)
            require(hypothetical.identity==record["source"]==offer["value"]["source"],
                    "Emitter changed the measured program")
        except EXCEPTIONS as err:
            held.append(dict(subject=job.address,reason=str(err)[:120]))
            continue
        occupied.add(u.path)
        changed.append((u.path,u.owner,modified))
        details.append(dict(subject=job.address,path=u.path,name=u.name,action=a.identity,
                         original=u.identity,projected=hypothetical.identity,
                         witness=key(offer["value"]),**span))
    next_project=project.imagine(project.revision,changed)if changed else project
    return next_project,details,held


def check_manifest(original,branch,protected,inventory,after,changes):
    """Every old obligation must still have the same location and literal contract."""
    require(set(original.files)==set(branch.files),"The source inventory changed")
    modified={k for k in original.files if original.manifest[k]!=branch.manifest[k]}
    expected={z["path"] for z in changes}
    same_files=(modified==expected and not modified&set(protected)and
                all(original.manifest[c["path"]]==c["before"]and branch.manifest[c["path"]]==c["after"]
                    and c["reversible"] for c in changes))
    loss=set(inventory.contracts)-set(after.contracts)
    different=[]
    for i,c in inventory.contracts.items():
        if i not in loss and c.requirement!=after.contracts[i].requirement:
            different.append(i)
    return dict(preserved=same_files,modified=sorted(modified),lost=sorted(loss),
                different=different,conflicts=len(after.conflicts),checks_unchanged=not loss and not different)


def examine(engine,history,project,limits=SearchLimits(),*,protected=(),person="owner",rescan=None,
            reader=None,notify=None):
    """Explicit local operation. Reports conflicts, unsupported checks and any remaining failures."""
    limits.validate()
    require(set(protected)<=project.files.keys() and person,"Missing protection or user scope")
    mind,panel=engine.mind,engine.panel
    ids=mind.identity,panel.identity,repair.teacher().identity
    if limits.learn_changes or any(m in repair.intervention.EXTENDED for m in limits.methods):
        ids+=repair.intervention.identity(),
    if limits.discover:
        from .reconsider import revision
        ids+=revision(),
    scope=key([project.name,person,panel.domain,panel.identity])
    preference=history.recall(project.name,"preferences",{}).get(scope)
    memory=history.recall(project.name,"episodes",[])
    earlier=history.recall(project.name,"map")
    character=Character(history.recall(project.name,"signals"))
    outlook=history.recall(project.name,"outlook",{})
    clock=start=time.monotonic()
    reader=reader or Readings()
    reader.bind(scope,limits.fresh)
    timings={}
    def phase(mark):
        nonlocal clock
        now=time.monotonic()
        timings[mark]=round(1000*(now-clock),4)
        if notify:notify(mark,timings[mark])
        clock=now

    request="Find disagreements with existing examples. Report only."if limits.checks_only else REQUEST
    if limits.study:request+=" Test earlier integer sequence behavior as a reusable hypothesis."
    hard=dict(project=project.name,roles="discover from observations",scope=scope,protected=sorted(protected),
              operation="inspect" if limits.checks_only else "repair",preview_only=True,
              model_ids=ids,reader=reader.tool,origin="explicit local sweep")
    eid=history.begin(project.name,project.revision,request,mind.identity,hard,limits.__dict__)
    scene=Scene(eid,project.name,project.revision,mind.identity)
    def step(state,data,**extra):history.step(history.tip,state,data,**extra)
    entry=scene.relate("project","source",project.summary())
    evidence=Collection(project)
    from . import restart
    hydration=restart.from_history(history,scope,reader,evidence,fresh=limits.fresh)
    survey=reader.scan(evidence)
    base=evidence.describe()
    seen=survey.summary()
    files={"inspection.json":canonical(dict(inventory=base,protocols={i:j.describe()
                 for i,j in evidence.contracts.items()},observations=survey.records))}
    report=scene.relate("isolated observations","measurement",
          dict(coverage=base["coverage"],scope=seen,evidence=digest(files["inspection.json"])),dict(source=entry))
    bodies=[v.body.encode()for k,v in project.files.items()if v.body is not None
            and (not earlier or earlier["manifest"].get(k)!=v.receipt)]
    step("observe",dict(evidence=seen,project=base,change=project.change(earlier)),blobs=bodies)
    phase("observe")
    induction=[]
    learned=None
    if limits.study:
        from .sequence import discover
        induction,experience,learned=discover(evidence,survey,limits.study,eid,person)
        files["learning.json"]=canonical(experience)
        source=scene.relate("responses to new experiments","measurement",
               dict(details=digest(files["learning.json"]),count=len(experience)),dict(prior=report))
        scene.relate("possible operations over a sequence","hypothesis",learned,dict(calls=source))
        phase("learn")

    task=scene.relate("investigate disagreements","intent",dict(request=request,scope=hard),
                  dict(project=entry,observation=report))
    failures={i:q for i,q in survey.records.items()if q["state"] in ("different","raised")}
    doubts={i:q["state"] for i,q in survey.records.items()if q["state"]in("unknown","conflict")}
    advisories=[dict(subject=i,path=evidence.contracts[i].unit.path,name=evidence.contracts[i].unit.name,
                     sample=q["example"],scope="observed type differs under compatible example equality")
                for i,q in survey.records.items() if q["state"]=="type difference"]
    step("interpret",dict(goal=task,source="explicit operation",conflicts=len(evidence.conflicts),
            failures=len(failures),advisories=advisories,open=len(doubts),release=False))
    attention,latent=project.focus(request,mind,8,"shared")
    nearby=EpisodicView(memory).neighbors(latent,mind.identity)
    center=scene.relate("initial focus","prediction",dict(earlier=nearby,locations=attention),
                        dict(task=task),latent=latent)
    forecast=self_estimate(outlook,"joint repair preview")
    pressure=character.feel(Experience(float(not earlier),float(bool(evidence.conflicts)),.6,.8,
                      forecast["estimated"],None,obstruction=float(bool(doubts))))
    locations={r["path"]:i for i,r in enumerate(attention)}
    by_definition={(evidence.contracts[i].unit.path,evidence.contracts[i].unit.name):i for i in failures}
    # A failed helper is a candidate explanation of its callers' failures.
    # Prioritize the most upstream fault and test the actual callers again.
    implicated={i:set()for i in failures}
    consequences=Counter()
    for i in failures:
        unit=evidence.contracts[i].unit
        for related in unit.helpers:
            dep=by_definition.get((unit.path,related["name"]))
            if dep and dep!=i:
                implicated[i].add(dep)
        consequences.update(implicated[i])
    def priority(i):
        record=failures[i]
        j=evidence.contracts[i]
        return (-int(record["state"]=="different"),len(implicated[i]),-consequences[i],-len(record["disagreements"]),
                -record["observed"],locations.get(j.unit.path,99),i)
    order=sorted(failures,key=priority)
    queue=[]
    selected_paths=set()
    for i in order:
        unit=evidence.contracts[i].unit
        if (unit.path in protected or unit.path in selected_paths or limits.checks_only or
             len(queue)>=limits.subjects or failures[i]["state"]!="different"):continue
        queue.append(i)
        selected_paths.add(unit.path)
    found=[]
    refs={}
    for i in order:
        u=evidence.contracts[i].unit
        item=dict(subject=i,path=u.path,line=u.first,name=u.name,reading=failures[i]["state"],
                selected=i in queue,example=failures[i]["example"],source=u.owner,
                preceding=sorted(implicated[i]),may_explain=consequences[i])
        found.append(item)
        refs[i]=scene.relate("counterexample","measurement",item,dict(origin=report,focus=center))
    step("focus",dict(pressure=pressure,attention=attention,subjects=found,unknown=doubts))
    phase("locate")

    jobs=[(i,evidence.contracts[i],limits.edits,limits.methods,scope,preference,ids,limits.learn_changes,limits.discover)
          for i in queue]
    tasks=[]
    if len(jobs)>1 and limits.parallel>1:
        with ProcessPoolExecutor(max_workers=min(len(jobs),limits.parallel),
                                 mp_context=multiprocessing.get_context("spawn"))as pool:
            for j,r in enumerate(pool.map(attempt,jobs),1):
                tasks.append(r)
                if notify:notify(f"{j}/{len(jobs)}",round(r["seconds"]*1000,3))
    else:
        for j,job in enumerate(jobs,1):
            tasks.append(attempt(job))
            if notify:notify(f"{j}/{len(jobs)}",round(tasks[-1]["seconds"]*1000,3))
    alternatives={}
    for result in tasks:
        address=result["subject"]
        record=dict(subject=address,report=key(result),proposals={
                   k:v["record"]for k,v in result["offer"].items()},
                   uncertainty=result.get("counterfactual"),error=result["error"])
        alternatives[address]=scene.relate("repair alternatives","hypothesis",record,dict(failure=refs[address]))
    files["search.json"]=canonical(tasks)
    assembled,plans,omitted=consider(project,evidence,tasks,"full",protected)
    refs_for_plan={f"subject{j}":alternatives[r["subject"]]for j,r in enumerate(plans)}
    proposal=scene.relate("combined intervention","hypothesis",
             dict(snapshot=assembled.revision,actions=plans),dict(goal=task,**refs_for_plan))
    step("imagine",dict(subjects=queue,combined=plans,omissions=omitted,
                        cost=[dict(subject=t["subject"],seconds=t["seconds"])for t in tasks]))
    phase("investigate")
    required=["at least one proposed edit","protected files and edit reversal","retained checks",
              "no lost prior success","all selected outcomes remeasured","no conflicting judgments",
              "unchanged working project","no lost mapped caller result"]
    scene.matter(proposal,[(n,True)for n in required])
    def test(j,ok,details,method="snapshot comparison"):
        scene.measure(proposal,required[j],ok,method,details)
    test(0,bool(plans),dict(count=len(plans)))
    new=Collection(assembled) if plans else evidence
    changed=check_manifest(project,assembled,protected,evidence,new,plans)
    test(1,changed["preserved"],changed)
    test(2,changed["checks_unchanged"],changed)
    picked={p["subject"]for p in plans}
    repeated=reader.scan(new,force=picked)if plans else survey
    retained={j for j,v in survey.records.items()if v["state"]=="agree"}
    passed={j for j,v in repeated.records.items()if v["state"]=="agree"}
    regressed=sorted(retained-passed)
    lost_calls=[]
    for j,r in survey.records.items():
        if j not in repeated.records:continue
        proposed=repeated.records[j]
        original=r.get("reading")
        if not original:continue
        updates=proposed.get("reading")
        results=updates["observed"]if updates else []
        prior=evidence.contracts[j].examples
        for n,v in enumerate(original["observed"]):
            if (v["ran"] and lab.equal(v["value"],prior[n][1]) and
                (n>=len(results)or not results[n]["ran"]or not lab.equal(results[n]["value"],v["value"]))):
                lost_calls.append([j,n])
    checks=repeated.summary()
    test(3,not regressed and not lost_calls,dict(regressions=regressed,lost=lost_calls,
                     original=seen["digest"],next=checks["digest"]),"new or identical execution evidence")
    verified=bool(plans) and all(t["subject"]in passed and
                    repeated.records[t["subject"]]["source"]==t["projected"] and
                    repeated.records[t["subject"]]["reading"]["producer"]["mode"]=="exact" for t in plans)
    test(4,verified if plans else None,dict(bundle=checks,selected=sorted(picked)),"isolated CPython repeat")
    conflict=bool(evidence.conflicts or new.conflicts or
        any(r["state"]=="conflict"for rec in (survey,repeated) for r in rec.records.values()))
    test(5,not conflict,dict(before=base["coverage"]["conflicts"],after=len(new.conflicts),
                              conflict=conflict),"independent execution and source agreement")
    callers=impact(project,assembled,[(q["path"],q["name"])for q in plans],
                   limit=min(2048,256*len(plans))) if plans else None
    test(7,not(callers["lost"]or callers["regressions"]or callers["before"]["cap"]
               or callers["after"]["cap"]) if callers else None,callers or dict(checked=False),
               "static call composition")
    current=not rescan or rescan().revision==project.revision
    test(6,current,dict(current=current,at=project.revision),"source version")
    gate=scene.assess(proposal)
    files["confirmation.json"]=canonical(dict(summary=checks,changes=changed,callers=callers,
              checks={i:r for i,r in repeated.records.items()if survey.records.get(i)!=r}))
    step("check",dict(coverage=checks,admission=gate,regressed=regressed,lost=lost_calls,conflict=conflict))
    phase("confirm")
    adopted=gate["satisfied"]
    left=sorted(set(failures)-(passed if adopted else set()))
    unknown=sorted(doubts)
    if limits.checks_only:label="inspection only"
    elif adopted:label="isolated preview"
    elif not failures and not doubts and not advisories and evidence.contracts and not conflict:
        label="mapped examples agree"
    else:label="hold"
    issues=[]
    if not current:issues.append("Project changed during the investigation")
    if conflict:issues.append("Conflicting evidence")
    if regressed or lost_calls:issues.append("A previously demonstrated result regressed")
    if callers:
        if callers["lost"]:issues.append("A previously established caller result is now unknown")
        if callers["regressions"]:issues.append("A previously passing caller check failed")
        if callers["after"]["failed"]:issues.append("A mapped caller check remains unsatisfied")
        if callers["after"]["undecided"]:
            issues.append("The static analysis could not resolve every caller. See the separate execution checks.")
        if callers["after"]["cap"]:issues.append("The static caller analysis reached its limit")
    if left:issues.append("Unresolved counterexamples remain")
    if unknown:issues.append("Some measured behavior is unknown")
    if advisories:issues.append("The example runner accepts an observed type difference")
    if not evidence.contracts:issues.append("No owned, supported example")
    if new.gaps:issues.append("Some definitions or examples are outside the measured set")
    action=dict(status=label,chosen=dict(revision=assembled.revision,edits=plans)if adopted else None,
               remaining=left,unknown=unknown,unverified=sorted(i for i in picked if i not in passed),
               questions=sum(bool(r.get("counterfactual"))for r in tasks),permission=None,
               external_changes=0,limitations=issues,general_correctness="unknown")
    outcome=scene.relate("isolated decision","choice",action,dict(change=proposal))
    step("decide",action)
    if adopted:
        files["proposal.patch"]=changes(project,assembled).encode()
        files["inverse.patch"]=changes(assembled,project).encode()
        for name in changed["modified"]:files["preview/"+name]=assembled.source(name).encode()
    records={n:digest(r)for n,r in files.items()}
    step("render",dict(outputs=records,live_write=False),blobs=list(files.values()))
    from . import agenda
    inspected=restart.location(history,scope,reader,records["inspection.json"])
    context=agenda.frame(project,eid,person,[(i["path"],i["name"])for i in found],hard,"inspection")
    reminder=dict(source=eid,revision=project.revision,request=key(request),kind="inspection",context=context,
               model=mind.identity,latent=latent.tolist(),outcome=label,decision=outcome,
               changes=assembled.revision if adopted else None)
    ledger=EpisodicView.update(memory,reminder)
    response=character.feel(Experience(.4,float(conflict),float(bool(left or doubts)),.8,
          forecast["estimated"],int(adopted)if queue else None,obstruction=float(bool(left))))
    updated=calibrate(outlook,"joint repair preview",forecast["estimated"],adopted if queue else None)
    from . import reconsider
    additions=list(induction)if current else []
    if learned is not None:learned=dict(learned,retained=len(additions))
    if adopted and limits.discover:
        for report in tasks:
            name=report["subject"]
            study=report.get("analysis",{}).get("cost",{}).get("renewed")
            if name in picked and study:
                ref=new.contracts[name]
                additions.append(reconsider.observe_relation(ref.unit.source,ref.unit.name,ref.examples,
                             repeated.records[name]["reading"],study,eid,person))
    procedures=reconsider.retain(history.recall(project.name,"procedure",[]),additions)
    step("remember",dict(recall=reminder,changes=changed,feeling=response,discoveries=additions,
                         measurement_link=inspected,prior_observations=hydration),
         memory=dict(map=project.index(),episodes=ledger,procedure=procedures,measurements=inspected,signals=character.memory(),
                     outlook=updated))
    previous=history.recall(project.name,"prospective",[])
    questions=[]
    for item in found:
        if item["subject"] in left:
            questions.append(goal(f"Does {item['name']} agree with its examples in the full application?",
                               "A projected function and a documented outcome disagree",eid,.85))
    for item in tasks:
        if item.get("counterfactual"):
            job=evidence.contracts[item["subject"]]
            questions.append(goal(f"Which behavior should {job.unit.name} have beyond observed inputs?",
                                  "Alternative edits disagree",eid,.9))
    schedule=agenda.update(character,context,previous,questions)
    step("reflect",dict(questions=schedule.focus,agenda=schedule.record,forecast=forecast,considered=len(tasks)),
                  memory=dict(prospective=schedule.queue))
    for item in [v for v in tasks if v.get("counterfactual")][:4]:
        imagined=dict(subject=item["subject"],opposing=item["counterfactual"],expected=None)
        scene.relate("test that would distinguish repairs","simulation",imagined,
                dict(change=alternatives[item["subject"]]))
        step("dream",imagined)
    snapshot=scene.publish()
    Scene.verify(snapshot)
    files["world.json"]=canonical(snapshot)
    records["world.json"]=digest(files["world.json"])
    step("finish",dict(external_changes=0,status=label,artifacts=records),blobs=[files["world.json"]])
    phase("remember")
    timings["total"]=round(1000*(time.monotonic()-start),3)
    brief=dict(study="project inspection",episode=eid,checkpoint=history.tip,source=project.summary(),
        scope=base["scope"],decision=action,artifacts=records,model=mind.identity,limits=limits.__dict__,
        coverage=base["coverage"],excluded=base["excluded"],detected=found,advisories=advisories,
        observed=seen,second=checks,history=hydration,learning=learned,
        request=request,diagnostics=issues,reviewed=len(queue),attention=attention,
        callers=None if not callers else dict(passed=callers["after"]["passed"],failed=callers["after"]["failed"],
             unresolved=callers["after"]["undecided"],cap=callers["after"]["cap"]))
    return Outcome(brief,[e for e in history.events if e.get("episode")==eid],files,timings)
