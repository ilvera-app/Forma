"""One engineer, one decision history. Source input is never an output destination."""
from __future__ import annotations

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass,field
import time

import numpy as np

from .agency import Character,Experience,goal,entropy,self_estimate,calibrate
from .concepts import execute,same,kind
from .deliberate import imagine,register,verify,decide,render_targets
from .effects import changes
from .history import History
from .intent import signed,resolve,readers,participants
from .mind import Mind,EpisodicView
from .paths import key,require,digest,canonical,read,sha,save,atomic,MODELS
from .reason import dream
from .taste import Panel
from .perception import Population
from .transfer import Library,record,phrase
from .world import Scene
from .requirements import read_limits,obligations
from .probe import choose_inputs,incorporate


@dataclass(frozen=True)
class Settings:
    budget:int=420
    assembly:int=24
    parallel:int=3
    alternatives:int=6
    language:str="full"
    method:str="shared"
    mute:tuple=()
    dream_steps:int=2
    new:bool=False
    practice:int|None=None
    radius:int=4
    deadline_ms:int|None=None
    require_ops:tuple=()
    forbid_ops:tuple=()
    extended:bool=True
    inquiries:int=3
    inquiry_mode:str="contrast"
    experimental_signals:bool=False
    documents:tuple=()
    learn_changes:bool=False
    discover:bool=False
    revisit:bool=True
    decompose:str="off"
    prefer_efficient:bool=True
    patterns:str="auto"
    from_callers:bool=True
    prefer_component:bool=True
    reopen:bool=False
    quantities:bool=False

    def validate(self):
        require(4<=self.budget<=10000 and 1<=self.assembly<=256 and 1<=self.parallel<=8
                and 1<=self.alternatives<=12 and 0<=self.dream_steps<=32
                and self.patterns in ("auto","off","effects","types")
                and self.language in ("full","receipt","off") and self.decompose in ("off","learned","ordered") and
                self.method in ("shared","random","literal","no_edit","no_taste","no_memory","local")
                and (self.deadline_ms is None or self.deadline_ms>0) and 0<=self.inquiries<=24
                and self.inquiry_mode in ("contrast","diverse","ordered","random","uniform")
                and (self.practice is None or self.practice in range(4)) and 0<=self.radius<=32,
                "Invalid control settings")
        return self


@dataclass
class Outcome:
    brief:dict
    events:list
    files:dict
    times:dict

    def export(self,folder=None):
        """Create a fresh preview and never overwrite an earlier run or project file."""
        from pathlib import Path,PureWindowsPath
        import tempfile
        import os
        from .paths import HOME
        from .project import relpath
        paths=set()
        for name,raw in self.files.items():
            path=PureWindowsPath(relpath(name))
            require(path.as_posix().casefold()not in paths and all(
                    not PureWindowsPath(part).is_reserved() and part==part.rstrip(" .")
                    and not set(part)&set('<>"|?*') and not any(ord(c)<32 for c in part)
                    for part in path.parts),"Ambiguous preview path")
            require(name.casefold()not in ("summary.json","decisions.json","timing.json"),"Reserved preview name")
            paths.add(path.as_posix().casefold())
            expected=self.brief.get("artifacts",{}).get(name)
            require(not expected or expected==digest(raw),"Preview content changed")
        require(set(self.brief.get("artifacts",{}))<=self.files.keys(),"Lost preview")
        if folder is None:
            dest=HOME/"build"
            dest.mkdir(parents=True,exist_ok=True)
            require(not dest.is_symlink() and not os.path.isjunction(dest)
                    and dest.resolve().parent==HOME,"Preview must remain local")
            root=Path(tempfile.mkdtemp(prefix=self.brief["episode"][:16]+"-",dir=dest))
        else:
            root=Path(folder)
            root.mkdir(parents=True,exist_ok=False)
        for name,value in self.files.items():
            dest=root/name
            require(dest.resolve().is_relative_to(root.resolve()),"Invalid output")
            atomic(dest,value)
        save(root/"summary.json",self.brief)
        save(root/"decisions.json",self.events)
        save(root/"timing.json",self.times)
        return root


def prior(current,earlier):
    if not earlier:
        return 1.
    total=max(1,len(current["manifest"]))
    return min(1.,sum(earlier["manifest"].get(k)!=v for k,v in current["manifest"].items())/total)


def uncertainty(options):
    p=[v.utility for v in options]
    if not p:
        return 1.
    if len(p)==1:
        return .25
    return float(np.clip(1.-(p[0]-p[1]),0.,1.))


def boundaries(project,goals,protected,meaning):
    explicit=set(protected)
    require(explicit<=project.files.keys(),"Protected file missing from project")
    inferred=set()
    for edge in meaning["proposals"]:
        if edge["desired"] or edge["predicate"]!="edit":
            continue
        actor=edge["subject"].casefold()
        for g in goals:
            tokens=[g.name,g.path.rsplit("/",1)[-1].split(".")[0],project.name,"project"]
            if actor in (k.casefold()for k in tokens):
                inferred.add(g.path)
    if meaning.get("role_overflow"):
        inferred.update(g.path for g in goals)
    return dict(explicit=sorted(explicit),conservative=sorted(inferred),all=sorted(inferred|explicit))


def workplan(board):
    return [dict(name=b.goal.name,concept=c.term.identity) for b,c in zip(*board)]


def brief_choice(boards,result):
    if result is None:
        return None
    branch,options,trial=result
    return dict(revision=branch.revision,candidate=trial["candidate"],effects=trial["effects"],
                targets=[dict(name=b.goal.name,relation=c.term.code,id=c.term.identity,
                              path=b.goal.path,program=c.program,judgment=c.measures,score=c.utility,
                              role=c.trace["route"],parent=c.candidate)for b,c in zip(boards,options,strict=True)])


class Engineer:
    def __init__(self,mind=None,library=None,panel=None):
        from .joint import Joint
        self.mind=mind or Joint()
        self.library=library or Library(name="whole-concepts"if isinstance(self.mind,Joint)else"concepts")
        self.panel=panel or Population("code")

    def work(self,history,project,brief,settings=Settings(),**options):
        from .service import work
        return work(self,history,project,brief,settings,**options)

    def pursue(self,history,project,brief,settings=Settings(),**options):
        from .partner import pursue
        return pursue(self,history,project,brief,settings,**options)

    def sweep(self,history,project,**options):
        from .sweep import examine
        return examine(self,history,project,**options)

    def live(self,history,project,brief,settings=Settings(),*,names=(),focus=0,
             supplied=(),protected=(),direction=None,person="owner",who="request",rescan=None,
             instruments=None,inferred=None):
        """One atomic unit of attention. A completed episode is required before reuse."""
        settings.validate()
        require(isinstance(brief,str) and brief.strip() and bool(person and who),"Missing speaker or brief")
        clock=time.monotonic
        beginning=clock()
        marker=beginning
        times={}
        def elapsed(label):
            nonlocal marker
            now=clock()
            times[label]=round((now-marker)*1000,3)
            marker=now
        previous_rows=self.mind.total_rows
        memory=lambda name,default=None:history.recall(project.name,name,default)
        scene_tip=history.tip
        earlier=memory("map")
        past=memory("episodes",[])
        procedures=memory("procedure",[])
        available=[item for item in procedures if item.get("person",key(person))==key(person)]
        waiting=memory("prospective",[])
        outlook=memory("outlook",{})
        opinions=memory("preferences",{})
        self_view=Character(memory("signals"),settings.mute)
        scope=key([project.name,person,self.panel.domain,self.panel.identity])
        instructions=dict(direction or {})
        instruments=instruments or {}
        contract=dict(protected=list(protected),scope=scope,direction=instructions,source=who,
                      measurement_sources={name:tool.identity()for name,tool in instruments.items()},
                      roles=list(names),focus=focus,examples=list(supplied),preview_only=True,
                      derived=inferred.brief()if inferred is not None else None,
                      audience=person,model=self.mind.identity,views=self.panel.identity,
                      concepts=self.library.meta["weights"],required=list(settings.require_ops),
                      forbidden=list(settings.forbid_ops))
        episode=history.begin(project.name,project.revision,brief,self.mind.identity,contract,settings.__dict__)
        scene=Scene(episode,project.name,project.revision,self.mind.identity)
        def step(phase,payload,memory=None,blobs=()):
            history.step(history.tip,phase,payload,memory=memory,blobs=blobs)
        received=scene.relate("request","source",dict(words=brief,author=who,person=person))
        now=project.index()
        delta=project.change(earlier)
        novelty=prior(now,earlier)
        changed=set(delta["affected"])
        source=scene.relate("project map","source",dict(revision=project.revision,index=key(now)))
        # Retain exact UTF-8 bytes for every addressable source. Unreadable files remain visible.
        bodies=[f.body.encode()for f in project.files.values()if f.body is not None
                and (not earlier or earlier["manifest"].get(f.path)!=f.receipt)]
        step("observe",dict(map=project.summary(),index=key(now),change=delta,
                            invalidated=len(changed),retained=len(bodies)),blobs=bodies)
        elapsed("observe")
        cited=list(names)or participants(project,brief,supplied,allow_new=settings.new)
        meaning=signed(brief,cited[:3],focus,settings.language)
        meaning.update(role_source="supplied"if names else "named in request" if cited else "unspecified",
                       role_overflow=cited[3:])
        if cited[3:]:
            meaning["unknown"].append("More than three potential participants")
        bindings=read_limits(brief,readers().lang.local)if settings.language!="off"else []
        limits=obligations(bindings,settings.require_ops,settings.forbid_ops)
        meaning.update(implementation_readings=bindings,implementation_checks=limits)
        intent_id=scene.relate("possible commitments","hypothesis",meaning,dict(request=received,world=source))
        word_view=phrase(brief,readers().lang.local)if settings.language!="off"else None
        estimates=self_estimate(outlook,"executable preview")
        uncertain=1. if meaning.get("evidence",{}).get("disagreements") else .5
        opening=self_view.feel(Experience(novelty,uncertain,1-estimates["estimated"],
                     min(1.,.35+len(changed)/max(1,len(project.files))),estimates["estimated"],None))
        controls=self_view.control(maximum=settings.budget)
        # On the predeclared removal study the fixed proposal cap produced more correct programs.
        # Signals still inform reflection but their search influence requires an explicit experiment.
        if not settings.experimental_signals:
            controls.update(attempts=settings.budget,exploration=.5,verify=.5,innovation=.5,attention=6)
        controls["experimental_search"]=settings.experimental_signals
        controls["revisit"]=settings.revisit
        controls["reopen"]=settings.reopen
        controls["quantities"]=settings.quantities
        controls["decompose"]=settings.decompose
        controls["patterns"]=settings.patterns
        scene.relate("initial response","reflection",opening,dict(goal=intent_id))
        step("interpret",dict(reading=meaning,assessment=estimates,signals=opening,allocation=controls))
        elapsed("interpret")
        focused,latent=project.focus(brief,self.mind,controls["attention"],settings.method)
        match=EpisodicView(past).neighbors(latent,self.mind.identity)
        goals,unresolved=resolve(project,brief,[v["path"]for v in focused],supplied=supplied,
                                 allow_new=settings.new,documents=settings.documents,inferred=inferred)
        if inferred is not None:
            scene.relate("necessary local effects","prediction",inferred.brief(),dict(project=source,request=intent_id))
        safety=boundaries(project,goals,protected,meaning)
        if meaning["role_overflow"]:
            unresolved.append(dict(problem="Too many possible roles",subjects=cited))
        watch=[g for g in goals if g.path in safety["all"]]
        goals=[g for g in goals if g.path not in safety["all"]]
        for g in watch:
            scene.relate("preserve interface and check effects","intent",g.describe(),dict(brief=intent_id))
        if watch and not goals:
            unresolved.append(dict(problem="Only protected targets are available"))
        attention=scene.relate("focus","prediction",dict(paths=focused,earlier=match),dict(goal=intent_id),latent=latent)
        cues=self.library.cue(word_view) if word_view is not None and not goals else []
        exploratory=[]
        if (not goals and not watch and not supplied and not meaning["role_overflow"] and not any(
                not x["desired"] and x["predicate"]=="edit" for x in meaning["proposals"])):
            from .initiate import unverified
            exploratory=unverified(self.mind,project,brief,focused,safety["all"])
            for idea in exploratory:
                scene.relate("unverified local change","hypothesis",idea,dict(focus=attention))
        step("focus",dict(paths=focused,similar=match,working=[g.describe() for g in goals],unresolved=unresolved,
                          suggestions=cues,unverified=exploratory,constraints=safety,read_only=[g.describe()for g in watch]))
        elapsed("focus")
        end=None if not settings.deadline_ms else beginning+settings.deadline_ms/1000
        from .continuity import contract as subject_key,support
        def subject(g):
            return subject_key(project,g,brief,instructions,safety["all"],limits,person)
        def plan(g,remaining=None):
            use=dict(controls)
            if remaining is not None:
                use["attempts"]=remaining
            elif g.name in instruments and settings.inquiries:
                use["attempts"]=max(1,int(.70*controls["attempts"]))
            board=imagine(g,self.mind,self.library,project,brief,word_view,use,scope,
                           self.panel,opinions.get(scope),available,settings.method,settings.alternatives,end,
                           requirements=limits,readings=bindings,extended=settings.extended,subject=subject(g))
            review=getattr(self.library,"review_board",None)
            if review and settings.method=="shared":review(board)
            return board
        if len(goals)>1 and settings.parallel>1:
            with ThreadPoolExecutor(max_workers=min(len(goals),settings.parallel)) as pool:
                boards=list(pool.map(plan,goals))
        else:
            boards=list(map(plan,goals))
        live=not end or clock()<end
        for board in boards:
            register(scene,intent_id,board)
        step("imagine",dict(plans=[b.describe()for b in boards],order=[g.name for g in goals],
                            budget_reached=not live))
        elapsed("imagine")
        questions={}
        spent=considered=0
        if instruments and live and settings.inquiries:
            for b in boards:
                tool=instruments.get(b.goal.name)
                if tool is not None:
                    queries=choose_inputs([v.term for v in b.options],[v.utility for v in b.options],
                        b.goal.examples,tool,min(128-len(b.goal.examples),settings.inquiries),
                        settings.inquiry_mode,uncertainty=controls["verify"])
                    questions[b.goal.name]=queries
                    for observation in queries:
                        scene.relate("reply to distinguishing call","measurement",observation,
                                     dict(goal=b.origin,source=source))
            if any(questions.values()):
                step("check",dict(inquiries=questions,permission=None))
                revised=[]
                for b in boards:
                    if not questions.get(b.goal.name):
                        revised.append(b)
                        continue
                    updated,reopen=incorporate(b,questions[b.goal.name],instruments[b.goal.name].origin)
                    extra=controls["attempts"]-b.search.evaluated
                    if reopen and extra>0 and (not end or clock()<end):
                        spent+=b.search.evaluated
                        considered+=b.search.offered
                        updated=plan(updated.goal,extra)
                    register(scene,intent_id,updated)
                    revised.append(updated)
                boards=revised
                live=not end or clock()<end
                step("imagine",dict(plans=[b.describe()for b in boards],order=[g.name for g in goals],
                                    budget_reached=not live,reconsidered=True))
            elapsed("acquisition")
        checks,receipt=verify(scene,boards,controls) if live else ({},dict(state="time limit"))
        if "seconds"in receipt:
            times["guest"]=round(receipt.pop("seconds")*1000,3)
        from . import conservation,effort
        economy=[]
        if live and settings.method=="shared"and settings.prefer_efficient:
            for b in boards:
                measure=effort.reorder(b,checks)
                if measure:
                    economy.append(measure)
                    scene.relate("compare required work","simulation",measure,dict(goal=b.origin))
        reductions=[]
        if live and settings.method=="shared"and settings.prefer_component:
            for b in boards:
                measure=effort.contained(b,checks)
                if measure:
                    reductions.append(measure)
                    scene.relate("compare nested explanations","simulation",measure,dict(goal=b.origin))
        rival=conservation.reconsider(boards,checks,available) if live and settings.method=="shared" else []
        for example in rival:
            scene.relate("alternative to a known transformation","simulation",example,
                         dict(previous=example["prior"],modified=example["alternative"]))
        default,chosen,trials=decide(scene,project,boards,checks,safety["all"],instructions,
                                     settings.assembly,watch) if live else (None,None,[])
        current=not rescan or rescan().revision==project.revision
        if not current:
            unresolved.append(dict(problem="Project changed during deliberation"))
            chosen=None
        if end and clock()>=end:
            unresolved.append(dict(problem="Decision time expired"))
            chosen=None
        if instructions and not chosen:
            unresolved.append(dict(problem="Directed alternative unavailable"))
        if unresolved:
            chosen=None
        step("check",dict(units=checks,guest=receipt,trials=trials,current=bool(current)))
        elapsed("check")
        recommended=brief_choice(boards,default)
        selected=brief_choice(boards,chosen)
        differs=bool(selected and recommended and selected["candidate"]!=recommended["candidate"])
        technical=bool(chosen)
        files={}
        predicted=estimates["estimated"]
        if not goals:
            status="needs evidence"
        elif not chosen:
            status="hold"
        elif project.revision==chosen[0].revision:
            status="already matches"
        else:
            status="checked preview"
        reasons=[]
        if not current:
            reasons.append("Source changed")
        if not goals:
            reasons.append("No checkable behavior mapped")
        reasons.extend("No matching expression for "+b.goal.name for b in boards if not b.options)
        if any(b.invalid and not b.options for b in boards):
            reasons.append("Observed implementation constraints or syntax eliminated candidates")
        reasons.extend(sorted(set(t["error"]for t in trials if t.get("error"))))
        from .deliberate import explain
        issues,cases,question=explain(trials,safety["all"])
        if not chosen and trials and not any(t["decision"]["satisfied"]for t in trials):
            reasons.extend(cases or ["Combined obligations did not pass"])
        if not technical and any(b.options for b in boards) and not trials:
            reasons.append("No jointly eligible choices")
        reasons.extend(e["problem"] for e in unresolved)
        for decision in rival:
            description=conservation.explanation(decision)
            if description:reasons.append(description)
        if recommended:
            for item in economy:
                if any(t["id"]==item["selected"]and t["name"]==item["name"]for t in recommended["targets"]):
                    reasons.append(item["name"]+" uses fewer intermediate sequences and supports more simulated inputs.")
        if recommended:
            for item in reductions:
                if any(t["id"]==item["selected"]and t["name"]==item["name"]for t in recommended["targets"]):
                    reasons.append(item["name"]+" uses a smaller part of a longer solution. Both fit the observed examples.")
        if differs:
            reasons.append("Human direction superseded the recommendation for this decision")
        choice=dict(status=status,chosen=selected,recommendation=recommended,disagreement=differs,
                    exploratory=exploratory,counterexamples=issues,competing_relations=rival,
                    requested=instructions,expiry=episode,pending=unresolved,reasons=reasons,resource_comparisons=economy,smaller_alternatives=reductions,
                    language_coverage="open",general_correctness="unknown",permission=None)
        links=dict(goal=intent_id,attention=attention)
        if selected:
            links["proposal"]=selected["candidate"]
        choice_id=scene.relate("decision","choice",choice,links)
        step("decide",choice)
        printed=[]
        if chosen:
            branch,items,trial=chosen
            patch=changes(project,branch)
            files["proposal.patch"]=patch.encode()
            files.update({f"preview/{p}":branch.source(p).encode()for p in branch.files
                          if project.manifest.get(p)!=branch.manifest[p]})
            binaries,printed=render_targets(branch,boards,items,radius=settings.radius)
            files.update(binaries)
            for evidence in printed:
                scene.relate("target","measurement",evidence,dict(decision=choice_id))
            outputs={k:digest(v)for k,v in files.items()}
            step("render",dict(artifacts=outputs,targets=printed,live_write=False),blobs=list(files.values()))
        elapsed("render")
        # Recalled material can guide attention but never bypass reevaluation.
        from . import agenda
        context=agenda.frame(project,episode,person,[(g.path,g.name)for g in [*goals,*watch]],
            [contract,safety,key(brief)])
        episode_note=dict(source=episode,revision=project.revision,request=key(brief),context=context,
                          model=self.mind.identity,latent=latent.tolist(),outcome=status,
                          decision=choice_id,changes=selected["revision"]if selected else None)
        episodes=EpisodicView.update(past,episode_note)
        library=list(procedures)
        if chosen:
            for b,c in zip(boards,chosen[1],strict=True):
                if not c.term.uses or not c.term.args:
                    continue
                stored=record(b.sit,c.term,episode,"observed in isolated preview")
                stored["revision"]=project.revision
                stored["person"]=key(person)
                stored["alternatives"]=[dict(term=o.term.code,id=o.term.identity,source=o.candidate)
                      for o in b.options if o is not c and checks[o.candidate]["decision"]["satisfied"]]
                stored["candidate"]=c.candidate
                stored["subject"]=subject(b.goal)
                stored["support"]=support(b.goal)
                library=[r for r in library if r.get("subject")!=stored["subject"]]+[stored]
        outlook=calibrate(outlook,"executable preview",predicted,technical if goals else None)
        measured=int(technical)
        split=np.mean([uncertainty(b.options)for b in boards]) if boards else 1.
        felt=self_view.feel(Experience(novelty,float(differs),float(split),.75,predicted,
                        measured if goals else None,None,float(not chosen),.85))
        scene.relate("response to outcome","reflection",felt,dict(decision=choice_id))
        step("remember",dict(episode=episode_note,recorded_concepts=len(library),state=self_view.memory(),
                           alternative=None if not differs else selected["candidate"]),
             memory=dict(map=now,episodes=episodes,procedure=library[-80:],signals=self_view.memory(),
                         outlook=outlook,preferences=opinions))
        # A question remains a question. History of a patch cannot imply that a live project changed.
        follow=[]
        if not boards:
            follow.append(goal("Which observed behavior would settle the request?",
                        "Missing examples or source",episode,1.,cost=1.))
        if question:
            follow.append(goal(question,"A specific example failed or could not be resolved",episode,1.,
                               surprise=predicted))
        for item in [*economy,*reductions]:
            probe=item["separation"]
            if probe:
                follow.append(goal(f"What should {item['name']} return on {probe['arguments']!r}?",
                    "The shorter alternative can differ from another supported implementation",episode,1.,surprise=.8))
        for decision in rival:
            test=decision.get("question")
            if test:
                follow.append(goal(f"What should {decision['name']} return on {test['arguments']!r}?",
                     "Current evidence cannot distinguish the earlier relation from its alternative",
                     episode,1.,surprise=.8))
        for b in boards:
            if (not chosen and not question) or not b.options:
                follow.append(goal(f"Which assumption blocked {b.goal.name}?",
                    "Unresolved behavior",episode,1.,surprise=predicted))
            if b.questions:
                q=b.questions[0]
                follow.append(goal(f"What should {b.goal.name} return on {q['call']!r}?",
                     f"{q['alternatives']} different predictions remain",episode,uncertainty(b.options),
                     cost=1.5,surprise=abs(measured-predicted)))
        for t in trials:
            if not t["decision"]["satisfied"] and t.get("effects"):
                follow.append(goal("Which other caller would change?",
                              "A joint plan failed its checks",episode,.8,cost=2.,surprise=.8))
                break
        if changed and earlier:
            follow.append(goal("Do prior conclusions survive the new revision?",
                         f"{len(changed)} files affected",episode,.75,cost=2.))
        work=agenda.update(self_view,context,waiting,follow)
        ranked=work.focus
        reflection=dict(estimated=predicted,observed=measured if goals else None,diary=outlook,
                        signals=felt,unstable=bool(differs or not technical),new_questions=follow,
                        priority=ranked[:8],next_allocation=self_view.control(maximum=settings.budget))
        scene.relate("open questions","reflection",reflection,dict(decision=choice_id))
        reflection.update(agenda=work.record)
        step("reflect",reflection,memory=dict(prospective=work.queue,reflection=reflection))
        dreams=[]
        ideas=[v for v in reversed(library)if v.get("person",key(person))==key(person)] or self.library.records
        for n in range(min(settings.dream_steps,len(ideas))):
            i=(n if library else (int(episode[:8],16)+n)%len(ideas))
            thought=dream(ideas[i],reflection["next_allocation"],episode+str(n))
            if thought:
                dreams.append(thought)
                scene.relate("counterfactual","simulation",thought,dict(reflection=choice_id))
                step("dream",thought)
        elapsed("memory")
        verdict=None
        if settings.practice is not None:
            attention_weights=dict(compose=1+.8*int(not technical),works=1+float(split),
                                   investigate=1+min(len(follow),5)/5.)
            step("practice",dict(assignment=settings.practice,attention=attention_weights,
                                 authorized_data="archived fit only",model=self.mind.identity))
            if hasattr(self.mind,"branch"):
                from .coach import study
                decision=study(self.mind,settings.practice,urgency=attention_weights)
            else:
                from .education import practice
                decision=practice(self.mind,settings.practice,attention=attention_weights)
            verdict=dict(candidate=decision["id"],incumbent=self.mind.identity,
                         outcome=decision["verdict"],scores=decision["evidence"],weights=decision["weights"],
                         separation=decision["separation"])
            scene.relate("candidate judgment","measurement",verdict,dict(incumbent=choice_id))
            step("judge",verdict)
            elapsed("practice")
        graph=scene.publish()
        Scene.verify(graph)
        files["world.json"]=canonical(graph)
        refs={p:digest(v)for p,v in files.items()}
        totals=dict(files=project.summary()["files"],goals=len(goals),world=len(graph["nodes"]),
                   latent_rows=self.mind.total_rows-previous_rows,proposed=considered+sum(b.search.offered for b in boards),
                   evaluated=spent+sum(b.search.evaluated for b in boards),joint=len(trials),dreams=len(dreams),
                   observations=sum(len(v)for v in questions.values()),refutations=sum(len(r["contradicted"])for rs in questions.values()for r in rs),
                   opinions=len(self.panel.prior),history=len(episodes))
        step("finish",dict(status=status,artifacts=refs,counts=totals,knowledge=choice_id,external_changes=0),
             blobs=[files["world.json"]])
        elapsed("finish")
        times["total"]=round((clock()-beginning)*1000,3)
        summary=dict(episode=episode,source=project.summary(),brief=brief,identity=person,before=scene_tip,
                checkpoint=history.tip,decision=choice,forecast=reflection,totals=totals,
                targets=printed,practice=verdict,inquiries=questions,artifacts=refs,model=self.mind.identity,
                limitations=["Source remains unchanged","Static dependencies may be incomplete",
                "Only isolated generated functions ran","Additional prose and unseen inputs remain open"])
        return Outcome(summary,[v for v in history.events if v.get("episode")==episode],files,times)
