"""Choose a route from a project's evidence. Work on one immutable source snapshot."""
from __future__ import annotations

import ast
import re
from collections import Counter,defaultdict
from dataclasses import dataclass
import time

from . import lab
from .intent import signed,participants,resolve,providers,readers,public_examples
from .agency import Character,Experience,self_estimate,calibrate,goal
from .mind import EpisodicView
from .engine import Outcome,Settings,boundaries
from .effects import changes
from .requirements import read_limits,obligations,examine
from .repair import investigate,teacher
from .world import Scene
from .paths import canonical,digest,require,key
from .project import Project,parse_python
from .python_edge import functions


def select(project,brief,names,extra=(),documents=(),*,allow_new=False,inferred=None):
    """Choose data-flow repair for a non-expression body, keeping who owns the evidence."""
    explicit=participants(project,brief,extra,allow_new=allow_new)
    wanted=set(explicit)|set(names)|{v[0]for _,v in public_examples(brief)}
    request=brief
    if not wanted and not extra and not documents and not allow_new:
        # Only infer a missing target if there is exactly one testable, named interface.
        definitions=providers(project)
        from .intent import test_examples
        visible={t for t,_,_,proof in test_examples(project,set(definitions),definitions)
                    if proof.get("owner")and len(definitions.get(t,()))==1}
        if len(visible)==1:
            request+="\n"+next(iter(visible))
        else:
            return [],[]
    queries,pending=resolve(project,request,[],supplied=extra,documents=documents,allow_new=allow_new,inferred=inferred)
    return queries,pending


def work(agent,history,project,brief,settings=Settings(),*,names=(),supplied=(),focus=0,protected=(),
         person="owner",direction=None,rescan=None,force=False,repair_budget=64,inferred=None):
    """Use one session and project identity for expression changes and ordinary routine repair."""
    settings.validate()
    require(isinstance(brief,str)and brief.strip(),"Missing request")
    options,missing=select(project,brief,names,supplied,settings.documents,allow_new=settings.new and not force,inferred=inferred)
    viable=[q for q in options if q.old and q.path not in protected]
    attempt=len(viable)==1 and (force or (len(options)==1 and viable[0].old.term is None))
    if (inferred is not None or not attempt) and not force:
        return agent.live(history,project,brief,settings,names=names,supplied=supplied,focus=focus,
                          protected=protected,person=person,direction=direction,rescan=rescan,inferred=inferred)
    return repair_episode(agent,history,project,brief,settings,options,missing,names=names,focus=focus,
              protected=protected,person=person,direction=direction,rescan=rescan,budget=repair_budget)


def repair_episode(agent,history,project,brief,settings,options,missing,*,names=(),focus=0,protected=(),
                   person="owner",direction=None,rescan=None,budget=64):
    settings.validate()
    require(0<budget<=160 and person and set(protected)<=project.files.keys(),"Invalid work scope")
    budget=min(settings.budget,budget)
    prior_time=clock=time.perf_counter()
    timing={}
    end=None if not settings.deadline_ms else clock+settings.deadline_ms/1000.
    def elapsed(label):
        nonlocal clock
        now=time.perf_counter()
        timing[label]=round((now-clock)*1000,3)
        clock=now
    who=project.name
    before=history.recall(who,"map")
    episodes=history.recall(who,"episodes",[])
    edits=history.recall(who,"edits",[])
    opinions=history.recall(who,"preferences",{})
    scope=key([who,person,"code",agent.panel.identity])
    signals=Character(history.recall(who,"signals"),settings.mute)
    diary=history.recall(who,"outlook",{})
    uncertainty=self_estimate(diary,"repair matches observed calls")
    names=list(names)or participants(project,brief)
    roles=names or [q.name for q in options]
    directive=dict(direction or {})
    info=dict(preview_only=True,reader=teacher().identity,editor=agent.mind.identity,artifacts=agent.panel.identity,
              scope=scope,targets=[q.describe()for q in options],protected=list(protected),roles=roles,
              requirements=list(settings.require_ops),forbidden=list(settings.forbid_ops),override=directive)
    eid=history.begin(who,project.revision,brief,agent.mind.identity,info,
                      dict(scheduling=settings.__dict__,repairs=budget))
    scene=Scene(eid,who,project.revision,agent.mind.identity)
    def step(state,data,**extra):history.step(history.tip,state,data,**extra)
    change=project.change(before)
    anchor=scene.relate("project map","source",project.summary())
    src=scene.relate("request","source",dict(statement=brief,owner=person))
    bodies=[v.body.encode()for k,v in project.files.items()if v.body is not None
            and (not before or before["manifest"].get(k)!=v.receipt)]
    step("observe",dict(source=project.summary(),index=key(project.index()),changes=change),blobs=bodies)
    meaning=signed(brief,roles[:3],focus,settings.language)
    meaning.update(role_overflow=roles[3:])
    protected_now=boundaries(project,options,protected,meaning)
    active=[q for q in options if q.path not in protected_now["all"]]
    readings=read_limits(brief,readers().lang.local)if settings.language!="off"else []
    checks=obligations(readings,settings.require_ops,settings.forbid_ops)
    hook=scene.relate("possible commitments","hypothesis",dict(proposals=meaning,operations=checks),
                      dict(request=src,world=anchor))
    opened=signals.feel(Experience(float(not before or bool(change.get("changed"))),
                          .8 if meaning.get("evidence",{}).get("disagreements")else 0.,.75,.9,
                          uncertainty["estimated"],None))
    controls=signals.control(maximum=settings.budget)
    step("interpret",dict(reading=meaning,method=readings,response=opened,allocation=controls))
    summary,latent=project.focus(brief,agent.mind,controls["attention"],settings.method)
    neighbors=EpisodicView(episodes).neighbors(latent,agent.mind.identity)
    close=scene.relate("focus","prediction",dict(files=summary,past=neighbors),dict(goal=hook),latent=latent)
    problems=[x["problem"]for x in missing]
    if len(roles)>3:problems.append("More than three candidate roles")
    if len(active)!=1:problems.append("Repair requires one unprotected, unambiguous routine")
    if len(options)>len(active):problems.append("Other named behaviors need a joint check")
    selected=active[0]if len(active)==1 else None
    if selected and any(k not in [selected.name]for k in directive):
        problems.append("Directed choice references a different goal")
    step("focus",dict(paths=summary,similar=neighbors,working=[q.describe()for q in active],
                constraints=protected_now,unresolved=missing,reasons=list(problems)))
    elapsed("sense")
    runner=None
    binding=None
    if selected and not problems:
        original=project.source(selected.path)
        binding=scene.relate("requested behavior","intent",selected.describe(),dict(brief=hook,location=close))
        try:
            runner=investigate(original,selected.name,selected.examples,request=brief,budget=budget,
                          mind=agent.mind,panel=agent.panel,scope=scope,memory=opinions.get(scope),
                          requirements=checks,bindings=readings,deadline=end,shared_ops=True,
                          learn_changes=settings.learn_changes)
            if settings.discover:
                from .reconsider import reopen
                reopen(runner,agent.mind,requirements=checks,bindings=readings,deadline=end)
        except (ValueError,TypeError,SyntaxError,RecursionError,OverflowError)as err:
            problems.append(str(err)[:200])
    alternatives={}
    guess={}
    if runner:
        possible=runner.statistics.get("renewed",{}).get("investigation")
        if possible:
            scene.relate("possible local effects","simulation",dict(observations=possible["observed"],
                       explanations=possible["experiments"],permission=None),dict(task=binding))
        for i in runner.schedules["full"]:
            item=runner.catalog[i]
            evidence=item.evidence()
            # Coordinates belong to the repair reader, never to the project encoder.
            guess[i]=scene.relate("role intervention","hypothesis",dict(proposal=evidence,
                sensor=teacher().identity,features=item.coordinates.tolist()),dict(task=binding))
            alternatives[i]=item.evidence()
    step("imagine",dict(route="control flow",proposals=alternatives))
    elapsed("investigate")
    selected_action=preferred=None
    rated=[]
    validated={}
    measured=[]
    distinction=None
    proposals={}
    if runner:
        rated=runner.decisions["full"]["verified"]
        preferred=runner.selection()
        selected_action=preferred
        if directive:
            choice=directive.get(selected.name)
            if choice=="shortest"and rated:
                selected_action=min((runner.catalog[k]for k in rated),key=lambda obj:len(obj.source))
            elif choice=="closest"and rated:
                selected_action=min((runner.catalog[k]for k in rated),key=lambda obj:obj.action.cost)
            elif choice in rated:selected_action=runner.catalog[choice]
            else:
                selected_action=None
                problems.append("Directed choice unavailable or unverified")
        if not rated:problems.append(runner.decisions["full"]["reason"])
        if len(rated)>1 and (not end or time.perf_counter()<end):
            distinction=runner.distinguish(maximum=min(8,settings.alternatives))
            scene.relate("unresolved effects","simulation",distinction,dict(goal=binding))
        for i in rated:
            item=runner.catalog[i]
            project_after=project.imagine(project.revision,[(selected.path,project.manifest[selected.path],item.source)])
            proposals[i]=project_after
            node=guess[i]
            predicates=("local operation restrictions","protected source unchanged","reversible edit",
                        "this emitted source passed all mapped calls")
            scene.matter(node,[(p,True)for p in predicates])
            valid=all(project_after.manifest[k]==project.manifest[k]for k in protected_now["all"])
            receipt=runner.final[i]
            same=(receipt.source==project_after.manifest[selected.path]and receipt.calls==runner.inputs
                   and receipt.matched(runner.expected) and receipt.origin["mode"]=="exact")
            reverse=item.action.reverse().apply(project_after.source(selected.path))==original
            scene.measure(node,predicates[0],item.constraints["permitted"],"source syntax",item.constraints)
            scene.measure(node,predicates[1],valid,"project comparison",dict(version=project_after.revision,
                            retained=protected_now["all"]))
            scene.measure(node,predicates[2],reverse,"inverse change",dict(version=project.revision,
                            edited=project_after.revision))
            scene.measure(node,predicates[3],same,"CPython in WASI",receipt.summary())
            validated[i]=scene.assess(node)
            measured.append(dict(artifact=project_after.revision,unit=receipt.source,
                                 agreement=same,source=project.revision))
        timing.update({"runtime_"+k:v for k,v in runner.times.items()})
    current=not rescan or rescan().revision==project.revision
    if not current:problems.append("Project changed during decision")
    if end and time.perf_counter()>=end:problems.append("Decision budget expired")
    if selected_action and not validated[selected_action.id]["satisfied"]:problems.append("Missing evidence")
    if problems:selected_action=None
    step("check",dict(current=bool(current),witnesses=measured,verification=validated,
                       public=None if runner is None else runner.original))
    elapsed("judge")
    def display(a):
        if not a:return None
        return dict(**a.evidence(),path=selected.path,name=selected.name,version=proposals[a.id].revision)
    dissent=bool(selected_action and preferred and selected_action.id!=preferred.id)
    witness=distinction and distinction["disagreement"]
    uncertainty_label=bool(witness)or len(rated)>1
    status="hold"
    if selected_action:status="competing previews"if uncertainty_label else"tested preview"
    decision=dict(status=status,chosen=display(selected_action),recommendation=display(preferred),
                  visible_alternatives=[display(runner.catalog[i])for i in rated],reasons=problems,
                  direction=directive,disagreement=dissent,expiry=eid,unresolved_example=witness,
                  unknown=["unseen inputs","unmapped dependencies","intent beyond checkable requirements"],
                  permission=None,external_changes=0)
    links=dict(goal=hook,location=close)
    if selected_action:links["proposal"]=guess[selected_action.id]
    stored=scene.relate("repair decision","choice",decision,links)
    step("decide",decision)
    files={}
    if runner:
        files["investigation.json"]=canonical(runner.summary())
    if selected_action:
        revised=proposals[selected_action.id]
        path=selected.path
        files["proposal.patch"]=changes(project,revised).encode()
        files["inverse.patch"]=changes(revised,project).encode()
        files["preview/"+path]=revised.source(path).encode()
        step("render",dict(revision=revised.revision,outputs={n:digest(r)for n,r in files.items()},live_write=False),
             blobs=list(files.values()))
    from . import agenda
    context=agenda.frame(project,eid,person,[(q.path,q.name)for q in options],[info,protected_now,key(brief)])
    episode_note=dict(source=eid,revision=project.revision,model=agent.mind.identity,latent=latent.tolist(),
                context=context,
                outcome=status,decision=stored,kind="recovery",request=key(brief))
    experience=dict(source=eid,version=project.revision,chosen=decision["chosen"],separation=witness,
                    alternatives=[c["id"]for c in decision["visible_alternatives"]],task="repair")
    score=None if runner is None else int(bool(selected_action))
    diary=calibrate(diary,"repair matches observed calls",uncertainty["estimated"],score)
    response=signals.feel(Experience(.8,float(dissent),float(uncertainty_label),.8,uncertainty["estimated"],
                                    score,obstruction=float(not selected_action)))
    from . import reconsider
    additions=[]
    if selected_action and runner.statistics.get("renewed"):
        additions.append(reconsider.observe_relation(selected_action.source,selected.name,
                 list(zip(runner.inputs,runner.expected,strict=True)),runner.final[selected_action.id].summary(),
                 runner.statistics["renewed"],eid,person))
    procedures=reconsider.retain(history.recall(who,"procedure",[]),additions)
    step("remember",dict(episode=episode_note,stored=experience,discoveries=additions),
         memory=dict(map=project.index(),procedure=procedures,edits=([*edits,experience])[-100:],
         episodes=EpisodicView.update(episodes,episode_note),outlook=diary,signals=signals.memory()))
    follow=[]
    if witness:
        follow.append(goal(f"Which result is correct for {selected.name}{tuple(witness['input'])!r}?",
                           "Candidates pass the same checks and predict different outcomes",eid,1.,surprise=.8))
    if not selected_action:
        follow.append(goal("What observation could make this repair possible?",
                           problems[0]if problems else "No supported change",eid,.9))
    else:
        follow.append(goal("Which caller could reveal a regression outside these observations?",
                           "The isolated function is only a part of the project",eid,.6,cost=2.))
    pending=agenda.update(signals,context,history.recall(who,"prospective",[]),follow)
    priority=pending.focus
    reflection=dict(next=priority[:4],response=response,well_defined=bool(selected_action and not witness))
    scene.relate("follow-up","reflection",reflection,dict(decision=stored))
    reflection.update(agenda=pending.record)
    step("reflect",reflection,memory=dict(prospective=pending.queue,reflection=reflection))
    if witness and settings.dream_steps:
        step("dream",dict(counterfactual=witness,observed_answer=None))
    verdict=None
    if settings.practice is not None:
        from .coach import study
        step("practice",dict(student=settings.practice,scope="archived fit"))
        candidate=study(agent.mind,settings.practice)
        verdict=dict(id=candidate["id"],incumbent=agent.mind.identity,verdict=candidate["verdict"],
                     evaluated=candidate["evidence"])
        step("judge",verdict)
    graph=scene.publish()
    Scene.verify(graph)
    files["world.json"]=canonical(graph)
    outputs={k:digest(v)for k,v in files.items()}
    step("finish",dict(external_changes=0,artifacts=outputs,status=status),blobs=[files["world.json"],
                                     *([files["investigation.json"]]if runner and not selected_action else [])])
    elapsed("remember")
    timing["total"]=round(1000*(time.perf_counter()-prior_time),3)
    result=dict(episode=eid,checkpoint=history.tip,source=project.summary(),brief=brief,identity=person,
                artifacts=outputs,model=agent.mind.identity,decision=decision,practice=verdict,
                assessment=reflection,sensor=info["reader"],study="repair",
                probes=None if not runner else runner.statistics,
                observed_calls=0 if not runner else len(runner.inputs),
                scope="eligible direct observations against an isolated module")
    return Outcome(result,[e for e in history.events if e.get("episode")==eid],files,timing)
