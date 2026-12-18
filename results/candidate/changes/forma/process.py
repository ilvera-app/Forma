"""Connect experimental learning, conditional planning, checking, reflection and recall."""
from __future__ import annotations

from . import dynamics
import time
from .agency import Character,Experience,goal,self_estimate,calibrate
from .dynamics import Dynamics,Instrument,Student,policy,judge_paths,evaluate,enact
from .engine import Outcome
from .paths import canonical,digest,key,require,sha
from .transitions import verify
from .world import Scene


def run(history,project,version,interface,observe,task,*,labels,signals,
        budget=1400,trials=256,proof=None,details=None,muted=(),context=None):
    """No production effects. Only the bounded resettable instrument is called.

    'task' expresses desired effects. The student is denied this object,
    action names, response names, checker state, and held-out judgments.
    """
    require(version and project and interface and len(labels)>1 and signals and
            1<=budget<=100_000 and 8<=trials<=4096,"Missing scope or out of budget")
    spec=dict(task)
    request=spec.pop("request")
    sequence_count=len(labels)
    domain=key([interface,labels,signals])
    book=history.recall(project,"dynamics",{})
    old=book.get(domain)
    same_world=bool(old and old["version"]==version)
    inherited=old["experiments"]if old else []
    identity=key([sha(__file__),sha(dynamics.__file__),domain])
    start=clock=time.perf_counter()
    times={}
    def elapsed(label):
        nonlocal clock
        now=time.perf_counter()
        times[label]=round(1000*(now-clock),4)
        clock=now
    hard=dict(interface=domain,actions=labels,visible=signals,obligations=[c.report()for c in spec["requirements"]],
              invariants=[c.report()for c in spec["throughout"]],possible_pasts=spec["starts"],
              allowed=spec["allowed"],prior=old["source"]if old else None,preview_only=True,context=context)
    episode=history.begin(project,version,request,identity,hard,
                   dict(queries=budget,judge=trials,steps=spec["limit"],muted=muted))
    scene=Scene(episode,project,version,identity)
    def step(state,data,**extra):history.step(history.tip,state,data,**extra)
    marker=scene.relate("world interface","source",dict(revision=version,observables=signals,choices=labels))
    recently=dict(previous=old["version"]if old else None,same_world=same_world,
                  new_world=version,prior_usable=False,saved_experiments=len(inherited))
    step("observe",recently)
    contract=scene.relate("outcome requested","intent",dict(request=request,scope=hard),dict(world=marker))
    step("interpret",dict(conditions=hard,source="explicit controlled task",unrestricted_language=False))
    character=Character(history.recall(project,"signals"),muted)
    diary=history.recall(project,"outlook",{})
    outlook=self_estimate(diary,"validated process model")
    event=character.feel(Experience(float(not same_world),0.,.85,1.,outlook["estimated"],None))
    controls=character.control(maximum=budget)
    step("focus",dict(response=event,controls=controls,model=outlook,queries=budget,transferred=inherited))
    elapsed("setup")
    # Only suffixes transfer. No earlier answers or original state IDs come along.
    instrument=Instrument(sequence_count,observe,version,budget)
    learner=Student(instrument,dimensions=inherited)
    model=learner.learn(exploration=controls["exploration"])
    report=learner.summary()
    training=canonical(instrument.transcript())
    discovery=scene.relate("new distinctions","experience",dict(**report,observations=digest(training)),
                           dict(world=marker))
    files={"experience.json":training}
    assignment=None
    analysis={}
    if model is not None:
        learned=scene.relate("possible dynamics","hypothesis",dict(states=len(model),description=model.identity),
                             dict(experiments=discovery))
        assignment=policy(model,**spec)
        # Discrimination and control read the same state and transitions. No hidden source is called here.
        states=[model.advance(x)for x in spec["starts"]]
        differences=[]
        for i,q in enumerate(states):
            for j,r in enumerate(states[:i]):
                distinguishing=model.difference(model,q,r,actions=spec["allowed"])
                differences.append(dict(left=j,right=i,test=distinguishing,
                     left_result=None if distinguishing is None else model.forecast(distinguishing,r),
                     right_result=None if distinguishing is None else model.forecast(distinguishing,q)))
        analysis=dict(questions=differences,forecast=assignment,commitment=key([model.pack(),assignment]))
        scene.relate("planned alternatives","simulation",analysis,dict(skill=learned,need=contract))
    else:
        learned=discovery
    # Freeze all predictions before the judge has access to a held response.
    step("imagine",dict(acquisition=report,model=analysis),blobs=[training])
    elapsed("learn")
    proposal=scene.relate("candidate version","hypothesis",
                    dict(commitment=analysis.get("commitment")),dict(skill=learned,task=contract))
    criteria=["all acquired responses agree","unseen responses agree","implementation agrees"]
    if proof:criteria.append("independent semantics agree")
    scene.matter(proposal,[(name,True)for name in criteria])
    checks={}
    evaluations=[]
    if model:
        observations=judge_paths(sequence_count,trials,excluded=instrument.responses)
        results=[(x,observe(x))for x in observations]
        require(not(set(observations)&instrument.responses.keys()),"Study contaminated")
        grade=evaluate(model,results)
        checks["new"]=grade
        checks["first"]=evaluate(learner.initial,results)
        checks["removed"]=evaluate(model.collapsed(),results)
        if old:
            prior_model=Dynamics.restore(old["model"])
            require(prior_model.identity==old["id"],"Corrupt previous skill")
            checks["previous"]=evaluate(prior_model,results)
            checks["difference"]=model.difference(prior_model)
        files["challenge.json"]=canonical(results)
        scene.measure(proposal,criteria[0],report["remaining_conflicts"]==0 and not instrument.conflict,
                      "prior interactions",dict(digest=digest(training),unresolved=report["remaining_conflicts"]))
        scene.measure(proposal,criteria[1],grade["mistakes"]==0,"separate trajectories",grade)
        elapsed("observe_new")
        translation,products=verify(model)
        checks["emitted"]=translation
        scene.measure(proposal,criteria[2],translation["equivalent"],"guest and WebAssembly",translation)
        elapsed("translate")
        if proof:
            privilege=proof(model)
            require(privilege["model"]==model.identity,"Checker replied about another hypothesis")
            checks["semantics"]=privilege
            scene.measure(proposal,criteria[3],privilege["agrees"],"independent theory",privilege)
        if assignment["plan"]:
            for prefix in spec["starts"]:
                result=enact(observe,prefix,assignment,spec["requirements"],spec["throughout"])
                if details:
                    result.update(before=details(prefix),after=details(result["finish"]))
                evaluations.append(result)
    released=scene.assess(proposal)
    step("check",dict(verification=checks,tests=evaluations,admission=released))
    elapsed("measure")
    admitted=released["satisfied"] and all(r["passed"]for r in evaluations)
    qualifies=bool(admitted and evaluations and len(evaluations)==len(spec["starts"]))
    reasons=[]
    if not model:reasons.append("Insufficient experimental evidence for a first hypothesis")
    if not released["satisfied"]:reasons.append("Independent evidence does not justify this version")
    if assignment and not assignment["plan"]:reasons.append(assignment["unresolved"])
    if evaluations and not all(r["passed"]for r in evaluations):reasons.append("A proposed action failed on replay")
    choice=dict(status="checked plan"if qualifies else"hold",proposal=assignment,selected=assignment if qualifies else None,
                local_skill=bool(admitted),scope="supplied isolated histories",permission=None,
                validated=qualifies,reasons=reasons,external_changes=0)
    node=scene.relate("outcome","choice",choice,dict(skill=proposal,intent=contract))
    step("decide",choice)
    if admitted:
        files.update(products)
        step("render",dict(outputs={name:digest(v)for name,v in products.items()},live_write=False),
             blobs=list(products.values()))
        book[domain]=dict(version=version,source=episode,id=model.identity,model=model.pack(),
                 experiments=learner.dimensions,evidence=key(checks),domain=domain)
    elif same_world and model and old["id"]==model.identity:
        # A known contradiction invalidates a prior use, independent of its past score.
        if report["remaining_conflicts"]or checks["new"]["mistakes"]or not all(t["passed"]for t in evaluations):
            del book[domain]
    feedback=character.feel(Experience(float(not same_world),float(not admitted),.3,1.,
          outlook["estimated"],int(admitted),obstruction=float(not qualifies)))
    diary=calibrate(diary,"validated process model",outlook["estimated"],admitted)
    step("remember",dict(retained=bool(admitted),active=book.get(domain,{}).get("id")),
         memory=dict(signals=character.memory(),outlook=diary,dynamics=book))
    pending=history.recall(project,"prospective",[])
    q=goal("What other sequence could disprove this model?"if admitted else
           "Which experience invalidated this hypothesis?",request,episode,.65,surprise=float(not admitted))
    scene.relate("reason to investigate","reflection",dict(question=q,feelings=feedback),dict(reason=node))
    step("reflect",dict(question=q,signals=feedback),memory=dict(prospective=character.intentions([q,*pending])[:48]))
    if model and old and checks.get("difference")is not None:
        trace=checks["difference"]
        simulated=dict(events=trace,new=model.forecast(trace),old=prior_model.forecast(trace),observed=None)
        scene.relate("different consequences in memory","simulation",simulated,dict(version=learned))
        step("dream",simulated)
    step("practice",dict(student=report.get("model"),training=digest(training),selection="local version only"))
    step("judge",dict(accepted=bool(admitted),evidence=checks,global_replacement=False))
    graph=scene.publish()
    Scene.verify(graph)
    files["world.json"]=canonical(graph)
    refs={f:digest(b)for f,b in files.items()}
    step("finish",dict(external_changes=0,artifacts=refs,status=choice["status"]),
        blobs=[files["world.json"],*([files["challenge.json"]]if "challenge.json"in files else [])])
    elapsed("commit")
    times["total"]=round(1000*(time.perf_counter()-start),3)
    brief=dict(episode=episode,checkpoint=history.tip,source=version,project=project,brief=request,
          signals=signals,actions=labels,acquisition=report,prior=recently,analysis=analysis,
          checks=checks,tests=evaluations,decision=choice,artifacts=refs,scope=hard,study="dynamics")
    return Outcome(brief,[e for e in history.events if e.get("episode")==episode],files,times)


def save_experiment(history,version="ordinary",mode="confirmed",*,budget=1400,trials=256,project="Dispatch",
                    payload=None,context=None):
    from . import workload,retry_check
    with workload.sandbox(version,payload=payload)as (origin,observe):
        return run(history,project,origin,"Dispatch",observe,workload.goals(mode),
                   labels=workload.ACTIONS,signals=workload.MESSAGES,budget=budget,trials=trials,
                   context=context,
                   proof=lambda machine:retry_check.close(version,observe,machine),
                   details=lambda w:observe(w,details=True))
