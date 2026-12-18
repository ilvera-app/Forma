"""Opt-in knowledge-to-plan bridge for an isolated, resettable instrument only."""
from . import agency,coordinates,dynamics as d,grounded
from .paths import canonical,digest,key,require,sha
from .world import Scene


def run(history,project,revision,observe,start,needs,*,budget=0,actions=2000,mode="infer",seed=1):
    """Use only the model bound to this interface and revision. Replay cannot authorize changes."""
    start=d.word(start,3)
    require(needs and all(n.values and all(0<=v<4 for v in n.values) for n in needs),"Missing goals")
    identity=key([sha(__file__),sha(coordinates.__file__),sha(coordinates.c.__file__),
                  sha(d.__file__),sha(grounded.__file__),sha(agency.__file__)])
    scope=key(["resettable-3x4",identity,project,revision,mode])
    book=history.recall(project,"dynamics",{})
    prior=book.get(scope)
    if prior:
        require(prior["source"]==scope and prior["digest"]==key({k:v for k,v in prior.items()
                if k!="digest"}),"Changed memory")
        if prior.get("disputed"):
            require(budget,"Disputed source requires fresh observations")
            prior=None
    require(budget or prior,"No usable knowledge of this revision")
    request=dict(start=start,goals=[n.report() for n in needs])
    preference=next((n.values[0] for n in needs if not n.test and n.desired),0)
    knowledge=coordinates.acquire(observe,scope,preference,seed,budget=budget,actions=actions,mode=mode,
                                 prior=prior) if budget else prior
    model=d.Dynamics.restore(knowledge["model"]) if knowledge["model"] else None
    samples={tuple(x):y for x,y in knowledge["records"]}
    errors=sum(not model or model.forecast(x)!=y for x,y in samples.items())
    plan=grounded.propose(model,errors,start,needs)
    # Lock the plan before accessing any fresh response. Keep replay costs separate.
    actual=[]
    def replay(x):
        y=d.effect(observe(x))
        require(y<4,"Invalid light")
        actual.append((x,y))
        return y
    result=d.enact(replay,start,plan,needs) if plan["plan"] else None
    bad=[]
    disputed=False
    for x,y in actual:
        if model.forecast(x)!=y:
            bad.append(dict(path=x,expected=model.forecast(x),actual=y))
        if x in samples and samples[x]!=y:
            disputed=True
        else:samples[x]=y
    episode=history.begin(project,revision,request,identity,dict(interface=scope),dict(queries=budget,actions=actions))
    scene=Scene(episode,project,revision,identity)
    def step(stage,detail,**kwargs):
        history.step(history.tip,stage,detail,**kwargs)
    source=scene.relate("instrument","source",dict(scope=scope))
    step("observe",dict(scope=scope,prior=prior["digest"] if prior else None))
    goal=scene.relate("joint effect","intent",request,dict(subject=source))
    step("interpret",request)
    memory=scene.relate("learned behavior","hypothesis" if budget else "recollection",knowledge,dict(world=source))
    step("focus",dict(model=memory,contradictions=errors))
    forecast=scene.relate("possible route","prediction",plan,dict(goal=goal,model=memory))
    scene.matter(forecast,[("joint goal",True),("forecast agreement",True)])
    step("imagine",dict(route=plan,model=knowledge["digest"]))
    require(not scene.assess(forecast)["satisfied"],"Prediction counted as measurement")
    if result:
        scene.measure(forecast,"joint goal",result["passed"],"device replay",result)
        scene.measure(forecast,"forecast agreement",not bad,"device replay",actual)
    assessment=scene.assess(forecast)
    step("check",dict(actual=actual,refutations=bad,assessment=assessment))
    status="checked replay" if assessment["satisfied"] else "hold"
    choice=scene.relate("preview","choice",dict(status=status),dict(route=forecast))
    step("decide",dict(status=status,external_changes=0))
    person=agency.Character(knowledge["person"])
    event=person.feel(agency.Experience(float(not prior),float(bool(bad)),float(not result),1.,
                float(bool(result)),float(assessment["satisfied"]),obstruction=float(bool(bad))))
    updated=dict(knowledge,records=list(samples.items()),person=person.memory(),disputed=disputed,
                conflicts=errors+len({tuple(b["path"]) for b in bad}),last_check=episode)
    updated.pop("digest")
    updated["digest"]=key(updated)
    book[scope]=updated
    diary=agency.calibrate(history.recall(project,"outlook",{}),"instrument "+scope,
                        1.,not bad if result else None)
    step("remember",dict(saved=updated["digest"]),memory=dict(dynamics=book,outlook=diary))
    scene.relate("response to evidence","reflection",dict(event=event,refutations=bad),dict(choice=choice))
    step("reflect",dict(surprise=person["surprise"],disputed=disputed))
    graph=scene.publish()
    Scene.verify(graph)
    packed=canonical(graph)
    step("finish",dict(world=digest(packed),external_changes=0,status=status),blobs=[packed])
    return dict(status=status,from_memory=bool(prior),queries=knowledge["added"] if budget else 0,
            replay=len(actual),model=model.identity if model else None,refutations=bad,
            conflicts=updated["conflicts"],disputed=disputed,scope=scope,
            path=result["finish"][len(start):] if result else None,surprise=person["surprise"])
