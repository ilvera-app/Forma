"""Project-scale application of a demonstrated change, with reversible proposals."""
from __future__ import annotations

from dataclasses import dataclass
import ast
import difflib
import time
from pathlib import Path
import numpy as np

from .agency import Character,Experience,goal
from .analogy import Edit,inspect,order,overlay,split
from .engine import Outcome
from .effects import changes,Connections
from .history import History
from .mind import Mind
from .paths import MODELS,require,key,digest,sha,read,canonical
from .project import Project,parse_python
from .taste import text_style,Panel,fit_hint
from .world import Scene


def demonstration(project,path,observed):
    before=project.source(path).splitlines()
    after=observed.splitlines()
    require(len(before)==len(after),"Only single-line demonstrations are represented")
    diff=[i for i in range(len(before)) if before[i]!=after[i]]
    require(len(diff)==1,"Example needs exactly one changed line")
    i=diff[0]
    return Edit(before[i],after[i],path,i+1)


def applied(profile,project,offers,*,limit=4,protected=()):
    plans=[]
    diagnostics=[]
    observed=set()
    rejected=set()
    for c in offers:
        path=c.edit.path
        if path in observed or path in rejected or path in protected:
            continue
        try:
            new=overlay(project,[c.edit])
        except (ValueError,TypeError,SyntaxError,RecursionError) as err:
            diagnostics.append(dict(id=c.edit.identity,cause=type(err).__name__))
            if len(diagnostics)>=48:
                break
            continue
        row=dict(**c.explain(),source=project.manifest[path],target=new.manifest[path],
                 preview=new.revision,grammar="Python compiled" if path.endswith(".py")else
                 "text splice only",restorable=True,behavior=None)
        observed.add(path)
        plans.append((c,row))
        if len(plans)>=limit:
            break
    return plans,diagnostics


def follow(history,project,seed,*,author="owner",protected=(),brief=None,limit=4,
           rescan=None,ranker=None,brain=None,direction=None):
    """Offer the first alternative separately. Other suggestions need their own evidence."""
    started=time.perf_counter()
    from .joint import Joint
    brain=brain or Joint()
    ranker=ranker or (brain.branch("follow")if hasattr(brain,"branch")else Mind(MODELS/"revision.npz"))
    require(1<=limit<=16 and set(protected)<=project.files.keys(),"Invalid scope or budget")
    original=project.source(seed.path)
    revised=seed.revise(original)
    require(seed.reverse().revise(revised)==original,"Example isn't reversible")
    prompt=brief or "Consider where else this change could apply."
    label=project.name
    contract=dict(observation=seed.identity,author=author,protected=list(protected),scope=project.revision,
                  revision_ranking=ranker.identity,preview_only=True,direction=direction)
    eid=history.begin(label,project.revision,prompt,brain.identity,contract,{"suggestions":limit})
    scene=Scene(eid,label,project.revision,brain.identity)
    def step(state,data,**extra):history.step(history.tip,state,data,**extra)
    demonstration=scene.relate("demonstration","source",seed.expression())
    prior=history.recall(label,"map")
    before=history.recall(label,"signals")
    character=Character(before)
    control=character.control()
    info=project.index()
    material=[f.body.encode()for f in project.files.values()if f.body is not None
              and (not prior or prior["manifest"].get(f.path)!=f.receipt)]
    material.append(revised.encode())
    step("observe",dict(project=project.summary(),delta=project.change(prior),example=seed.expression(),
                 effect=digest(revised.encode())),blobs=material)
    rule=scene.relate("possible repeated change","hypothesis",dict(context=seed.neighbors,
                    input=seed.removed,output=seed.added),dict(origin=demonstration))
    step("interpret",dict(change=rule,excluded=seed.path,negative=list(protected),settled=False))
    lines=original.splitlines()
    at=seed.line-1
    nearby="\n".join(lines[max(0,at-2):at]+lines[at+1:at+3])
    files=((p,f.body)for p,f in project.files.items()if f.body is not None and
           p not in protected and Path(p).suffix==Path(seed.path).suffix)
    items,x,stats=inspect(seed,files,ranker,proximity=nearby)
    step("focus",dict(coverage=stats,budget=control,maximum=limit))
    # Compare simpler contextual alignment with a learned ordering. Use the
    # development-preferred context baseline for the first review by default.
    offers=order(items,"prior")
    rank={v.edit.identity:i for i,v in enumerate(order(items,"learned"))}
    proposals=[]
    traces={}
    for c in offers[:64]:
        note=c.explain()
        note["learned_rank"]=rank[c.edit.identity]+1
        candidate=scene.relate("rebinding","hypothesis",note,dict(source=rule))
        traces[c.edit.identity]=candidate
        proposals.append(note)
    step("imagine",dict(options=proposals))
    plans,issues=applied(None,project,offers[:64],limit=limit,protected=protected)
    reversal=[]
    for c,row in plans:
        node=traces[c.edit.identity]
        scene.matter(node,[("exact source and inverse",True),("observed behavior",True)])
        scene.measure(node,"exact source and inverse",True,"independent source comparison",row)
        status=scene.assess(node)
        require(not status["satisfied"],"A reversible edit cannot establish intended behavior")
        reversal.append(dict(note=row,bound=status))
    current=rescan is None or rescan().revision==project.revision
    step("check",dict(branches=reversal,rejected=issues,source_current=current))
    own=plans[0] if plans else None
    target=own if not direction else next((v for v in plans if v[0].edit.identity==direction),None)
    if not current:
        target=None
    recommendation=own[1] if own else None
    chosen=target[1] if target else None
    decision=dict(status="review only" if chosen else "hold",recommendation=recommendation,selected=chosen,
              agreement=bool(chosen and own and target==own),alternatives=[row for _,row in plans],
              constraints=list(protected),source_current=current,permission=None,applied=False,
              missing=["Whether the other location should change","Observed behavior of the edited software"])
    node=scene.relate("recommendation","choice",decision,dict(demonstration=demonstration))
    step("decide",decision)
    files={}
    if target:
        branch=overlay(project,[target[0].edit])
        files["proposal.patch"]=changes(project,branch).encode()
        files["inverse.patch"]=changes(branch,project).encode()
        path=target[0].edit.path
        files["preview/"+path]=branch.source(path).encode()
        step("render",dict(source=project.revision,proposed=branch.revision,
                          proof=target[1],executed=False),blobs=list(files.values()))
    previously=history.recall(label,"edits",[])
    lesson=dict(source=eid,version=project.revision,demonstration=seed.expression(),actual_target=None)
    step("remember",lesson,memory=dict(map=info,edits=(previously+[lesson])[-100:]))
    question=goal("What would distinguish the corresponding location from a coincidental match?",
                  "Observed one change, not the intended extent",eid,.9,impact=.8)
    signals=character.feel(Experience(.8,0.,.75,.8,.5,None,obstruction=float(not chosen)))
    prior_questions=history.recall(label,"prospective",[])
    step("reflect",dict(question=question,reaction=signals),
         memory=dict(signals=character.memory(),prospective=(prior_questions+[question])[-48:]))
    graph=scene.publish()
    Scene.verify(graph)
    files["world.json"]=canonical(graph)
    assets={p:digest(t) for p,t in files.items()}
    step("finish",dict(external_changes=0,artifacts=assets,status=decision["status"]),
         blobs=[files["world.json"]])
    return Outcome(dict(episode=eid,checkpoint=history.tip,project=project.summary(),brief=prompt,
            decision=decision,artifacts=assets,example=seed.expression(),coverage=stats),
            [e for e in history.events if e.get("episode")==eid],files,
            dict(total=round(1000*(time.perf_counter()-started),3)))
