"""Experimental hidden-state learning for a three-action, four-symbol resettable simulator.
Use the normal predictive session for planning, replay, contradiction handling and subsequent recall.
"""
from importlib.metadata import version

from . import agency,aliases,dynamics as d,factored_memory,hidden_signal,latent,predictive_session as ps
from .paths import canonical,digest,key,require,sha
from .world import Scene


def scope(project,revision):
    engine=key([revision,version("python-sat"),sha(__file__),sha(aliases.__file__),
                sha(factored_memory.__file__),sha(hidden_signal.__file__),sha(latent.__file__)])
    build,address=ps.signature(project,engine,3,None)
    return engine,build,address


def learn(history,project,revision,observe,*,seed=631,budget=384,actions=2000,checks=24):
    """Validation on new paths is paid separately and cannot improve the frozen benchmark."""
    require(24<=checks<=512 and revision and project,"Missing exercise scope or check budget")
    engine,build,address=scope(project,revision)
    book=dict(history.recall(project,"dynamics",{}))
    entry=book.get(address,{})
    old=entry.get("packet")
    candidate=latent.acquire(observe,address,0,seed,budget=budget,actions=actions,prior=old)
    frozen=candidate["digest"]
    model=d.Dynamics.restore(candidate["model"]) if candidate["model"] else None
    evidence={tuple(x):y for x,y in candidate["records"]}
    probes=[]
    person=agency.Character(old.get("person") if old else None)
    if model and not candidate["conflicts"]:
        seed2=int(key([seed,frozen])[:12],16)
        for x in d.judge_paths(3,checks,excluded=evidence,seed=seed2,shortest=9,longest=24):
            forecast=model.forecast(x)
            actual=d.effect(observe(x))
            require(actual<4,"Invalid response")
            probes.append([x,forecast,actual])
            evidence[x]=actual
            miss=float(actual!=forecast)
            person.feel(agency.Experience(1.,miss,.5,1.,1.,1.-miss,obstruction=miss))
    errors=sum(not model or model.forecast(x)!=y for x,y in evidence.items())
    packet=latent.signed(dict(candidate,diagnostics=candidate.get("probes",[]),
                     records=list(evidence.items()),probes=probes,conflicts=errors,person=person.memory()))
    report=dict(method=packet["method"],queries=candidate["added"],presses=candidate["steps"],
           review_queries=len(probes),review_presses=sum(len(x) for x,_,_ in probes),
           conflicts=errors,recalled=bool(old),frozen=frozen,checked=packet["digest"],scope=address)
    episode=history.begin(project,engine,"Investigate hidden state",build,dict(interface=address),
                          dict(queries=budget,presses=actions,review=checks))
    scene=Scene(episode,project,engine,build)
    def step(stage,detail,**kwargs):history.step(history.tip,stage,detail,**kwargs)
    source=scene.relate("instrument","source",dict(revision=revision,scope=address))
    step("observe",dict(revision=revision,parent=candidate["parent"]))
    aim=scene.relate("predict future outcomes","intent",dict(checks=checks),dict(source=source))
    step("interpret",dict(checks=checks))
    step("focus",dict(previous=entry.get("agenda",[]),method=packet["method"]))
    theory=scene.relate("hidden memory","hypothesis",candidate,dict(goal=aim,subject=source))
    scene.matter(theory,[("new predictions",True)])
    step("imagine",dict(commitment=frozen))
    if probes:scene.measure(theory,"new predictions",not errors,"separate reset paths",probes)
    verdict=scene.assess(theory)
    require(verdict["satisfied"]==(not errors and len(probes)==checks),"Incorrect evidence gate")
    step("check",dict(probes=probes,assessment=verdict))
    step("decide",dict(eligible_for_replay=verdict["satisfied"]))
    book[address]=dict(packet=packet,last=episode,agenda=[] if verdict["satisfied"] else
        [agency.goal("Refine hidden memory","Unexplained transition",episode,1.)])
    step("remember",report,memory=dict(dynamics=book))
    step("reflect",dict(surprise=person["surprise"],unresolved=errors))
    graph=scene.publish()
    Scene.verify(graph)
    packed=canonical(graph)
    step("finish",dict(world=digest(packed),external_changes=0),blobs=[packed])
    return report


def run(history,project,revision,observe,request):
    engine,_,_=scope(project,revision)
    return ps.run(history,project,engine,observe,request,width=3,budget=0,strict=True)
