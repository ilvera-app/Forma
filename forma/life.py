"""Voluntary, bounded research after a request. No timer, background service or hidden write."""
from __future__ import annotations

from dataclasses import replace
import time
import random

from .agency import Character,Experience,goal
from .concepts import Term,execute,kind,value,same
from .engine import Outcome
from .history import CURRENT,EVENT
from .intent import documented_examples as docs
from .mind import Mind
from .paths import key,canonical,digest,require
from .reason import dream,distinguish,interventions
from .transfer import Library,record,roles
from .world import Scene


def episode(history,mark=None):
    cur=mark or history.tip
    state=history.get(CURRENT,at=cur)
    require(state and state["phase"]=="finish","A finished decision is required")
    parts={}
    target=state["episode"]
    while cur:
        e=history.get(EVENT,at=cur)
        if not e:
            break
        if e["phase"]=="restore":
            cur=e["payload"]["version"]
            continue
        if e.get("episode")!=target:
            break
        parts.setdefault(e["phase"],[]).append(e["payload"])
        if e["phase"]=="start":
            break
        cur=history.db.parents[cur]
    require("start"in parts and "finish"in parts,"Incomplete decision lineage")
    return state,parts


def rethink(history,project,engine,limit=4,practice=None):
    """Choose an open issue, seek more evidence, then invent and try opposing examples.

    The checks concern the semantics of prior hypotheses. A document can
    contradict one. Neither the document nor a dream licenses a live edit.
    """
    require(1<=limit<=32,"Bounded reflection required")
    start=time.monotonic()
    p=project.name
    old=history.recall(p,"episodes",[])
    require(old,"The project has no prior work")
    last=old[-1]
    memory=history.recall(p,"procedure",[])
    state=history.recall(p,"signals")
    character=Character(state)
    questions=history.recall(p,"prospective",[])
    from . import agenda
    scope=last.get("context")or agenda.frame(project,last["source"],"legacy",[],last["source"])
    require(scope["project"]==key(p)and scope["episode"]==last["source"],"Detached question context")
    context=dict(scope,revision=project.revision)
    memory=[v for v in memory if not v.get("person") or v["person"]==context.get("person")]
    priorities=agenda.update(character,context,questions).focus
    if last["revision"]!=project.revision:
        chosen=goal("What needs rechecking in this revision?","Earlier evidence is stale",last["source"],1.)
    else:
        chosen=priorities[0] if priorities else goal("Can a previous answer be refuted?",
                                                     "No externally assigned task",last["source"],.7)
    cur=history.tip
    target=None
    while cur:
        e=history.get(EVENT,at=cur)
        if e and e.get("episode")==last["source"] and e.get("phase")=="finish":
            target=cur
            break
        cur=history.db.parents[cur]
    require(target,"Missing project memory")
    last_state,old_parts=episode(history,target)
    assessment=old_parts["decide"][0]["chosen"]
    repair=last.get("kind")=="recovery"
    previous=old_parts["imagine"][0].get("plans",[])
    labels=[b["goal"]for b in previous]
    if repair and assessment:
        labels.append(assessment["name"])
    communication=docs(project,labels)
    active=character.control()
    contract=dict(source=target,question=chosen,preview_only=True,permitted_practice=practice)
    eid=history.begin(p,project.revision,chosen["question"],engine.mind.identity,contract,{"work":limit})
    scene=Scene(eid,p,project.revision,engine.mind.identity)
    def step(phase,details,**kw):
        history.step(history.tip,phase,details,**kw)
    prior=scene.relate("prior decision","recollection",dict(source=target,judgment=last["outcome"]))
    delta=project.change(history.recall(p,"map"))
    changed=last["revision"]!=project.revision
    step("observe",dict(source=target,changed=changed,delta=delta,additional_docs=communication))
    question=scene.relate("intention","question",chosen,dict(origin=prior))
    step("interpret",dict(chosen=chosen,external_instruction=None))
    step("focus",dict(candidates=priorities,attention=active))
    offers=[]
    for b in previous:
        for i in b["alternatives"]:
            offers.append(dict(goal=b["goal"],candidate=i["concept"],cost=i["size"],source=target))
    seed=key([p,target,eid,chosen])
    rng=random.Random(seed)
    rng.shuffle(offers)
    considered=offers[:limit]
    step("imagine",dict(previous_hypotheses=considered,diagnosis_only=True))
    observations=[]
    separating=[]
    comparisons=[]
    docs_count=0
    if repair and assessment and not changed:
        from . import lab
        issue=old_parts["decide"][0].get("unresolved_example")
        name=assessment["name"]
        if issue:
            separating.append(dict(name=name,input=issue["input"],status="open",
                    evidence=issue["alternatives"],source=target))
        statements=communication.get(name,[])[:limit]
        if statements:
            material=old_parts["finish"][0]["artifacts"]["preview/"+assessment["path"]]
            source=history.read_blob(material).decode()
            (outcome,),_=lab.execute([source],name,[v["arguments"]for v in statements],mode="exact")
            for record,r in zip(statements,outcome.results):
                witness=dict(name=name,document=record,forecast=r["value"],
                     agrees=lab.equal(r["value"],record["statement"])if r["ran"]else None,
                     claim="isolated candidate measured against documented text",trace=outcome.origin)
                observations.append(witness)
                scene.relate("document agreement","measurement",witness,dict(question=question))
                docs_count+=1
    elif last.get("kind")=="inspection" and not changed:
        # A question generated by contrasting repair candidates has no known answer.
        for item in old_parts.get("dream",[])[:limit]:
            separating.append(dict(subject=item["subject"],status="open",
                   candidate_predictions=item["opposing"],source=target))
    elif assessment and not changed:
        byname={v["name"]:Term.read(v["relation"])for v in assessment["targets"]}
        types={g["name"]:tuple(kind(i)for i in g["examples"][0][0])for g in old_parts["focus"][0]["working"]}
        for name,t in byname.items():
            for sample in communication.get(name,[])[:limit]:
                if len(sample["arguments"])!=len(types[name]):
                    continue
                actual=execute(t,[sample["arguments"]])
                witness=dict(name=name,document=sample,forecast=actual,
                   agrees=same(actual[0],sample["statement"])if actual else None,
                   claim="simulation compared with documented text")
                observations.append(witness)
                scene.relate("document agreement","measurement",witness,dict(question=question))
                docs_count+=1
        for plan in considered:
            name=plan["goal"]
            a,b=byname[name],Term.read(plan["candidate"])
            if a.identity!=b.identity:
                comparison=distinguish(a,b,types[name])
                comparisons.append(comparison)
                scene.relate("symbolic comparison","measurement",comparison,dict(question=question))
                if comparison.get("result")=="distinct":
                    separating.append(dict(name=name,**comparison))
    counts=dict(formal=len(comparisons),distinct=len(separating),documents=docs_count,
                contradictions=sum(v["agrees"] is False for v in observations),proven_user_intent=0)
    step("check",dict(formal=comparisons,documents=observations,counts=counts))
    reason=("source changed" if changed else "counterevidence" if counts["contradictions"]
            else "open prediction" if separating else "no new real outcome")
    response=dict(reason=reason,prior_result=target,live_write=False,
                  remaining=chosen,distinguishing_inputs=separating,permission=None)
    step("decide",response)
    step("remember",dict(preserved=target,observed=counts,imaginary_promoted=0))
    new=[]
    if changed:
        new.append(goal("Recompute assumptions on the changed project","Earlier evidence is stale",eid,1.))
    for observation in observations:
        if observation["agrees"]is False:
            new.append(goal(f"Why does {observation['name']} contradict {observation['document']['path']}?",
                      "A second source conflicts with the earlier proposal",eid,1.,surprise=1.))
    for item in separating:
        if "subject"in item:
            new.append(goal("Which earlier counterexample has acquired an observed outcome?",
                    "Unverified alternative",eid,.7,impact=.7,cost=2.))
            continue
        new.append(goal(f"What should {item['name']} do on {item['input']}?",
                    "Competing models have different outcomes",eid,.7,impact=.7,cost=2.))
    reaction=character.feel(Experience(.8*bool(new),min(1,counts["contradictions"]),
                   .7 if separating else .45,.6,.5,None,obstruction=float(not new),chance_to_learn=.8))
    # Rotate old questions after investigation. Unsettled business stays in the ledger.
    schedule=agenda.update(character,context,questions,new,worked=chosen["id"])
    step("reflect",dict(reaction=reaction,new=new,unresolved=len(schedule.focus),agenda=schedule.record),
         memory=dict(signals=character.memory(),prospective=schedule.queue,
                     reflection=dict(source=target,reason=reason,last=chosen,comparison=comparisons)))
    library=memory or engine.library.records
    imagined=[]
    for i in range(limit):
        skill=rng.choice(library)
        alt=dream(skill,active,seed+str(i))
        if alt:
            imagined.append(alt)
            scene.relate("opposing world","simulation",alt,dict(goal=question))
            step("dream",alt)
    verdict=None
    if practice is not None:
        from .education import practice as coach
        step("practice",dict(split=practice,model=engine.mind.identity,permitted_data="archived fit"))
        if hasattr(engine.mind,"branch"):
            from .coach import study
            judge=study(engine.mind,practice)
        else:
            judge=coach(engine.mind,practice)
        verdict=dict(id=judge["id"],evidence=judge["evidence"],verdict=judge["verdict"])
        step("judge",verdict)
    snapshot=scene.publish()
    Scene.verify(snapshot)
    raw=canonical(snapshot)
    step("finish",dict(external_changes=0,world=digest(raw),counts=counts),blobs=[raw])
    return Outcome(dict(episode=eid,source=project.summary(),brief=chosen["question"],decision=response,
           checkpoint=history.tip,counts=counts,dreams=imagined,observations=observations,practice=verdict),
           [e for e in history.events if e.get("episode")==eid],{"world.json":raw},
           {"total":round((time.monotonic()-start)*1000,3)})
