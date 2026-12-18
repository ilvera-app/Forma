"""Creative review inside the same history. A chosen direction is not a permanent taste."""
from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
import math
import time

import numpy as np

from .agency import Character,Experience,goal
from .engine import Outcome
from .history import History
from .mind import Mind
from .paths import key,canonical,require,digest
from .taste import Panel,DOMAINS,fit_hint,camera,text_style
from .world import Scene
from .perception import Population


@dataclass(frozen=True)
class Artifact:
    name:str
    raw:bytes
    observation:dict|None=None

    def summary(self):
        require(bool(self.raw)and 0<len(self.name)<=180 and len(self.raw)<16*1024**2,"Invalid artifact")
        return dict(label=self.name,content=digest(self.raw),size=len(self.raw),observed=self.observation)

    def traits(self,domain,brief):
        if domain=="visual":
            return camera(BytesIO(self.raw)),[0.,0.,0.,0.,float(bool(brief)),0.]
        text=self.raw.decode("utf8")
        return text_style(text),fit_hint(brief,text)


def consider(mind,panel,items,brief,scope,preference=None):
    """Rank distinct alternatives. Never send a person's choice into a prediction of that choice."""
    traits,hints=zip(*(t.traits(panel.domain,brief)for t in items))
    if isinstance(panel,Population):
        axes=panel.traits([t.raw for t in items])
        assessment=panel.assess(mind,traits,hints,scope,preference,traits=axes)
        return axes,assessment
    assessment=panel.assess(mind,traits,hints,scope,preference)
    return traits,assessment


def compare(history,project,domain,brief,artifacts,person="owner",*,observation=None,direction=None,
            mind=None,panel=None,muted=(),sources=None,rendered=None,critique=None):
    """An observed choice must have a producer. An override expires with this episode."""
    require(domain in DOMAINS and 2<=len(artifacts)<=32 and brief and person,"Review requires alternatives")
    require(direction is None or type(direction)is int and 0<=direction<len(artifacts),"Invalid direction")
    if observation is not None:
        require(observation["reply"]in ("first","second","tie") and observation.get("producer")
                and len(artifacts)==2 and observation.get("receipt"),"Missing direct observation")
    start=time.monotonic()
    mind=mind or Mind()
    panel=panel or Population(domain)
    require(panel.domain==domain,"Mismatched taste")
    scope=key([project,person,domain,panel.identity])
    preferences=history.recall(project,"preferences",{})
    old=preferences.get(scope)
    character=Character(history.recall(project,"signals"),muted)
    summaries=[i.summary() for i in artifacts]
    require(len({i["content"] for i in summaries})==len(summaries),"Alternatives must be distinct")
    if observation is not None:
        require(observation.get("scope",scope)==scope and
                observation.get("alternatives",[s["content"]for s in summaries])==[s["content"]for s in summaries],
                "This response was about another choice")
    rendered=dict(rendered or {})
    require(not {"summary.json","world.json","selected.html","timing.json","decisions.json"}&set(rendered),
            "Reserved output path")
    rendered_pins={k:digest(v)for k,v in rendered.items()}
    if rendered:
        for i,s in enumerate(summaries):
            proof=s["observed"]
            require(proof and rendered_pins[f"studies/{i+1}.html"]==proof["source"]and
                    rendered_pins[f"studies/{i+1}-1200.png"]==s["content"] and
                    all(rendered_pins[f"studies/{i+1}-"+str(p["width"])+".png"]==p["image"]
                        for p in proof["observations"]),"Creative record is not about these pixels")
    revision=key([summaries,rendered_pins])
    hard=dict(project=project,person=person,domain=domain,direction=direction,scope=scope,
              panel=panel.identity,preview_only=True)
    episode=history.begin(project,revision,brief,mind.identity,hard,{"items":len(artifacts)})
    scene=Scene(episode,project,revision,mind.identity)
    def step(state,data,**extra):
        history.step(history.tip,state,data,**extra)
    a=scene.relate("creative direction","source",dict(brief=brief,person=person))
    items=[scene.relate("artifact","source",s,dict(brief=a)) for s in summaries]
    step("observe",dict(alternatives=summaries,source=sources),blobs=[t.raw for t in artifacts])
    step("interpret",dict(goal=brief,scope=scope,direction=direction,understood=None))
    attitude=character.control()
    step("focus",dict(domain=domain,identity=person,attention=attitude,items=len(items),
                      previous=old["experiences"] if old else 0))
    views,assessment=consider(mind,panel,artifacts,brief,scope,old)
    if critique is not None:
        assessment["direction_estimates"]=critique
        scene.relate("possible aesthetic fit","prediction",critique,dict(brief=a))
    options=[]
    for i,(ident,v)in enumerate(zip(items,assessment["estimate"])):
        options.append(scene.relate("reaction","prediction",dict(estimate=v,dissent=assessment["disagreement"][i]),
                              dict(artifact=ident,request=a)))
    step("imagine",assessment)
    eligible=[]
    checks=[]
    for j,item in enumerate(artifacts):
        note=item.observation
        check=note.get("within_bounds") if note else None
        checks.append(dict(index=j,artifact=items[j],technical=check))
        if check is not False:
            eligible.append(j)
        if check is not None:
            scene.relate("technical observations","measurement",note,dict(artifact=items[j]))
    step("check",dict(checks=checks,brief_satisfaction=None,technical_claim="recorded checks only"))
    own=max(eligible,key=lambda j:assessment["estimate"][j]) if eligible else None
    selected=own if direction is None else direction if direction in eligible else None
    response=dict(own=own,direction=direction,selected=selected,disagree=own is not None and
                  selected is not None and own!=selected,expiry=episode,
                  held=selected is None,domain=domain,permission=None)
    scene.relate("creative recommendation","choice",response,{f"option{j}":v for j,v in enumerate(options)})
    step("decide",response)
    if rendered:
        if selected is not None:
            rendered["selected.html"]=rendered[f"studies/{selected+1}.html"]
        step("render",dict(outputs={k:digest(v)for k,v in rendered.items()},live_write=False),
             blobs=list(rendered.values()))
    event=dict(updated=False,scope=scope)
    reward=None
    if observation is not None:
        delta=panel.revise(old,views[0],views[1],observation["reply"],scope)
        preferences[scope]=delta
        event.update(updated=True,response=observation,before=key(old),after=key(delta),count=delta["experiences"])
        if "curiosity"in delta:
            event.update(directions=len(delta["mass"]),tension=delta["tension"],
                         curiosity=delta["curiosity"],delight=delta["delight"])
        reward=None if observation["reply"]=="tie"or own is None else int((observation["reply"]=="first")==(own==0))
        scene.relate("observed preference","experience",event,dict(first=items[0],second=items[1]))
    step("remember",event,memory=dict(preferences=preferences))
    forecast=assessment["estimate"][own] if own is not None else .5
    gap=float(max(assessment["disagreement"]))
    change=character.feel(Experience(1./(1+assessment["history"]),float(response["disagree"]),
                        min(1.,.25+gap*2),.55,forecast,reward,reward,obstruction=float(selected is None)))
    step("reflect",dict(reaction=change,response_observed=observation is not None,
                        open="Perceived taste does not settle brief fit"),memory=dict(signals=character.memory()))
    graph=scene.publish()
    Scene.verify(graph)
    graph_bytes=canonical(graph)
    rendered["world.json"]=graph_bytes
    hashes={p:digest(v)for p,v in rendered.items()}
    step("finish",dict(status="review",world=digest(graph_bytes),artifacts=hashes,external_changes=0),blobs=[graph_bytes])
    return Outcome(dict(episode=episode,checkpoint=history.tip,project=project,domain=domain,brief=brief,
                        observations=summaries,assessment=assessment,decision=response,feedback=event,model=mind.identity,
                        artifacts=hashes,
                        limitations=["A reaction is a prediction","Prose fit and general technical quality remain open"]),
                   [e for e in history.events if e.get("episode")==episode],rendered,
                   {"total":round((time.monotonic()-start)*1000,3)})
