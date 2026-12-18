"""One opt-in learning, planning and verification loop for two resettable interfaces."""
from . import agency,contextual,coordination,coordinates,deliberation as de,dynamics as d,grounded,influence,relational
from .paths import canonical,digest,key,require,sha
from .world import Scene


def signature(project,revision,width,bits):
    build=key([sha(__file__),*[sha(m.__file__) for m in (agency,contextual,coordination,coordinates,
                de,d,grounded,influence,relational)]])
    return build,key(["experimental-relations",build,project,revision,width,bits])


def history_model(observe,source,width,cap,actions,seed,goal,old):
    records=old.get("records",[]) if old else []
    def checked(x):
        if reader.events+len(x)>actions:raise coordinates.StopActions
        return d.effect(observe(x))
    reader=d.Instrument(width,checked,source,len(records)+cap)
    reader.responses={tuple(x):y for x,y in records}
    person=agency.Character(old.get("person") if old else None)
    model,log=relational.learn(reader,goal,seed,person,use_parts=False)
    return de.digest_packet(dict(source=source,mode="live",model=model.pack() if model else None,
           records=reader.transcript()["observations"],steps=reader.events,added=reader.cost-len(records),
           conflicts=sum(not model or model.forecast(x)!=y for x,y in reader.responses.items()),
           parent=old.get("digest") if old else None,person=person.memory(),**log))


def simulate(k,source,request):
    if k.get("conflicts") or k.get("disputed"):return None
    if "fields" in k:return de.forecast(k,source,**request,strict=False)
    if k.get("model"):
        p=d.policy(d.Dynamics.restore(k["model"]),**request)
        return p if p["plan"] else None


def replay(k,observe,request,proposal):
    fresh=[]
    if "fields" in k:
        x=request["start"]
        for a,pred in proposal["steps"]:
            y=d.effect(observe(a,x))
            require(y<1<<k["bits"],"Invalid response")
            fresh.append(([a,x],y,pred))
            x=y
            if y!=pred:break
        return (x&request["mask"])==request["value"],fresh
    model=d.Dynamics.restore(k["model"])
    def checked(x):
        y=d.effect(observe(x))
        fresh.append((list(x),y,model.forecast(x)))
        return y
    passed=True
    for start in request["starts"]:
        trial=d.enact(checked,start,proposal,request["requirements"],request.get("throughout",()))
        passed&=trial["passed"]
    return bool(passed),fresh


def revise(k,fresh,person):
    visible="fields" in k
    if visible:records={(a,x):y for a,x,y in k["observations"]}
    else:records={tuple(x):y for x,y in k["records"]}
    disputed=bool(k.get("disputed"))
    errors=[]
    for path,y,predicted in fresh:
        x=tuple(path)
        if x in records and records[x]!=y:disputed=True
        else:records[x]=y
        if y!=predicted:errors.append([path,y,predicted])
    state=dict(k,person=person.memory(),disputed=disputed)
    if visible:state["observations"]=[[a,x,y] for (a,x),y in records.items()]
    else:state["records"]=[[list(x),y] for x,y in records.items()]
    if errors:state["conflicts"]=len(errors)
    return de.digest_packet(state),errors


def run(history,project,revision,observe,request,*,width,bits=None,budget=0,actions=2000,
        seed=751,strict=True,preference=None):
    """Zero learning budget still requires replay. bits=None denotes histories, otherwise configuration access."""
    require(budget>=0 and width>0 and project and revision,"Invalid scope")
    visible=bits is not None
    build,scope=signature(project,revision,width,bits)
    book=dict(history.recall(project,"dynamics",{}))
    entry=book.get(scope,{})
    old=entry.get("packet")
    if old:
        require(old["digest"]==de.digest_packet(old)["digest"] and old["source"]==scope,"Corrupt memory")
        require(not old.get("disputed"),"Opposing responses under same revision")
    require(budget or old,"No matching revision")
    if visible:
        goal=request["mask"]
        contract=dict(request)
    else:
        goal=request["requirements"][0].values[0]
        contract=dict(request,requirements=[v.report() for v in request["requirements"]],
                      throughout=[v.report() for v in request.get("throughout",())])
    if preference is not None:goal=preference
    saved=entry.get("agenda",[])
    trace=[]
    label="observations" if visible else "records"
    previous=len(old[label]) if old else 0
    if not budget:k=old
    elif visible:k,trace=de.study(observe,scope,seed,goal,bits=bits,width=width,cap=budget,prior=old)
    else:k=history_model(observe,scope,width,budget,actions,seed,goal,old)
    confidence=de.assess(k)
    total=len(k[label])
    route=simulate(k,scope,request) if not strict or confidence["stable"] else None
    locked=key([k["digest"],route,contract])
    ok,fresh=replay(k,observe,request,route) if route else (False,[])
    require(locked==key([k["digest"],route,contract]),"Changed proposal after measurement")
    episode=history.begin(project,revision,contract,build,dict(interface=scope),dict(learning=budget,strict=strict))
    scene=Scene(episode,project,revision,build)
    def step(stage,detail,**kwargs):history.step(history.tip,stage,detail,**kwargs)
    source=scene.relate("instrument","source",dict(interface=scope,configuration_access=visible))
    step("observe",dict(previous=old.get("digest") if old else None,prior_observations=previous))
    aim=scene.relate("joint effect","intent",contract,dict(source=source))
    learned=scene.relate("predictive relations","hypothesis" if budget else "recollection",k,dict(subject=source))
    step("interpret",contract)
    step("focus",dict(confidence=confidence,acquired=total-previous,priorities=saved,stages=trace))
    candidate=scene.relate("possible route","prediction",dict(plan=route,lock=locked),dict(model=learned,need=aim))
    scene.matter(candidate,[("goal",True),("predicted transitions",True)])
    step("imagine",dict(route=route,lock=locked))
    require(not scene.assess(candidate)["satisfied"],"Prediction promoted to measurement")
    agreed=all(y==pred for _,y,pred in fresh)
    if fresh:
        scene.measure(candidate,"goal",bool(ok),"isolated replay",fresh)
        scene.measure(candidate,"predicted transitions",agreed,"isolated replay",fresh)
    assessment=scene.assess(candidate)
    step("check",dict(actual=fresh,assessment=assessment))
    success=assessment["satisfied"]
    status="checked" if success else "hold"
    node=scene.relate("outcome","choice",dict(status=status),dict(candidate=candidate))
    step("decide",dict(status=status,permission=None))
    person=agency.Character(k["person"])
    diary=history.recall(project,"outlook",{})
    estimate=agency.self_estimate(diary,scope)["estimated"]
    event=person.feel(agency.Experience(float(not old),float(not agreed),float(not confidence["stable"]),
          1.,estimate,float(success) if fresh else None,obstruction=float(not success)))
    updated,errors=revise(k,fresh,person)
    diary=agency.calibrate(diary,scope,estimate,success if fresh else None)
    question=agency.goal("Check the predicted transition","Counterexample" if errors else "Insufficient evidence",
                     episode,1.,surprise=person["surprise"])
    pending=[] if success else person.intentions([question,*saved])[:8]
    book[scope]=dict(packet=updated,agenda=pending,last=episode)
    step("remember",dict(saved=updated["digest"]),memory=dict(dynamics=book,outlook=diary))
    scene.relate("model review","reflection",dict(errors=errors,feelings=event),dict(choice=node))
    step("reflect",dict(next=pending,calibration=diary.get(scope)))
    graph=scene.publish()
    Scene.verify(graph)
    packed=canonical(graph)
    step("finish",dict(world=digest(packed),external_changes=0,status=status),blobs=[packed])
    return dict(status=status,acquired=total-previous,checked=len(fresh),recalled=bool(old),
                refuted=errors,disputed=updated["disputed"],confidence=confidence,route=route,
                before=k["digest"],after=updated["digest"],scope=scope,agenda=len(pending),
                surprise=person["surprise"])
