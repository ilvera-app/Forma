"""A reproducible project story. Every exercise input and scripted choice is marked.

This is an integration demonstration over controlled interfaces, not an
independent qualification set. The test script supplies order and operations.
"""
from __future__ import annotations

from dataclasses import replace
import json
from pathlib import Path
import tempfile
import time

from .engine import Engineer,Settings,Outcome
from .handoff import compose, registered
from .history import History
from .life import rethink, episode
from .paths import HOME, STATE, canonical, digest, key, read, require, save, atomic
from .process import save_experiment
from .project import Project
from .walkthrough import EXAMPLE, BRIEF
from .world import Scene

DOCUMENT = "guide/waiting.md"
NOTES = """# Corrections to the waiting clock

The clock can run backward after an adjustment. A customer never receives
a negative duration. Sample amounts are in cents.

billable(-3, 5) -> 0
billable(-1, 8) -> 0
billable(0, 0) -> 0
charge(0, 10) -> 0
"""
PROTECTED = ("ferry/invoice.py","tests/test_billing.py",DOCUMENT)
ITEMS = ([7,3,5],[-3,5,4],[2,6,4],[0,10,4])
EXPECTED = (15,0,8,0)


def specimen(name):
    project = Project.scan(EXAMPLE,name)
    return project.imagine(project.revision, [(DOCUMENT,None,NOTES)])


def profile(history, project):
    memory = history.recall(project,"signals",{})
    return dict(steps=memory.get("steps",0),values=memory.get("values",{}),
                questions=sum(q.get("status","active")=="active" for q in history.recall(project,"prospective",[])),
                skills=len(history.recall(project,"procedure",[])),
                models=len(history.recall(project,"dynamics",{})))


def edition(history, batch, project, mind, request, direction, context):
    """Use a fixed set of measured artifacts, without generating a new set after selection."""
    from .review import Artifact,compare
    source = history.confirm(batch)
    edition = batch.brief
    _,saved = episode(history,source["checkpoint"])
    items = saved["observe"][0]["alternatives"]
    require(key(items)==key(edition["observations"]), "Changed alternatives")
    rendered = {n:b for n,b in batch.files.items() if n.startswith("studies/")}
    choices = [Artifact(s["label"],rendered[f"studies/{j+1}-1200.png"],s["observed"])
               for j,s in enumerate(items)]
    return compare(history,project,"visual",request,choices,direction=direction,mind=mind,
                   sources=dict(batch=source,context=context,selection="scripted exercise"),
                   rendered=rendered)


def check_run(history, name, project, data, runs, bundle, include_visuals):
    """Decide on this one multi-step preview. Every source must still be addressable."""
    receipts = {label:history.confirm(outcome) for label,outcome in runs.items()}
    require(all(r["project"]==name for r in receipts.values()),"Another project in the evidence")
    questions = [
        "Original project is unchanged",
        "Earlier interpretation was challenged",
        "All four document examples now agree",
        "Both targets were emitted from the selected branch",
        "Composed execution matches the four fixture outcomes",
        "Two timeout histories saved one computed amount in both database versions",
        "The cost-limited model did not receive clearance",
        "The earlier memory survived restoration",
        "No local practice candidate replaced the general model",
    ]
    reports = [
        (specimen(name).revision==project.revision,dict(source=project.revision)),
        (runs["challenge"].brief["counts"]["contradictions"]==2,
            runs["challenge"].brief["observations"]),
        (len(runs["recheck"].brief["observations"])==4 and
            all(r["agrees"] is True for r in runs["recheck"].brief["observations"]),
            runs["recheck"].brief["observations"]),
        (len(runs["revise"].brief["targets"])==2 and all(r["wasm"].get("exported")is True
            for r in runs["revise"].brief["targets"]),receipts["revise"]),
        (tuple(t["observed"] for t in data["invoice"]["observations"])==EXPECTED and
             data["invoice"]["translation"]["covered"],data["invoice"]),
        (all(v["confirmed"]==2 and v["cents"]==data["invoice"]["observations"][0]["observed"]
             for v in data["delivery"].values()) and len(data["delivery"])==2,data["delivery"]),
        (runs["budget"].brief["decision"]["selected"] is None,receipts["budget"]),
        (data["restore"]["agrees"],data["restore"]),
        (runs["start"].brief["model"]==runs["revise"].brief["model"] and
            not runs["start"].brief["practice"]["outcome"]["decision"].startswith("promote"),
             runs["start"].brief["practice"]),
    ]
    if include_visuals:
        questions += ["Selected cover shows the delivered amount at both observed widths",
                      "Scripted direction expires without training a human preference"]
        visual = runs["cover"]
        record = visual.brief
        pick = record["decision"]["selected"]
        facts = record["observations"][pick]["observed"]
        request = runs["direction"].brief
        after = runs["expire"].brief
        selected = request["decision"]["selected"]
        reports += [(facts["within_bounds"] and len(facts["observations"])==2 and all(
            v["metrics"]["note"]==data["copy"] for v in facts["observations"]),
            dict(selection=pick,tests=facts,delivery=key(data["delivery"]))),
            (request["decision"]["disagree"] and selected!=pick and
             not request["feedback"]["updated"] and after["decision"]["selected"]==pick and
             not after["feedback"]["updated"],dict(request=receipts["direction"],later=receipts["expire"]))]
    clock = time.perf_counter()
    revision = key([project.revision,receipts,dict((k,digest(v))for k,v in bundle.items()),data])
    actor = runs["revise"].brief["model"]
    request = "Check that the measured outcomes can be carried through this local project preview."
    eid = history.begin(name,revision,request,actor,
                        dict(steps=receipts,checks=questions,preview_only=True),dict(attempts=1))
    scene = Scene(eid,name,revision,actor)
    def log(part,record,**kw):
        history.step(history.tip,part,record,**kw)
    references = {k:scene.relate("prior result","recollection",r) for k,r in receipts.items()}
    log("observe",dict(snapshots=receipts))
    task = scene.relate("acceptance conditions","intent",dict(checks=questions,source="exercise"))
    log("interpret",dict(scope="scripted integration exercise",checks=questions))
    log("focus",dict(dependencies=list(references)))
    offered = scene.relate("joined preview","hypothesis",dict(revision=revision),dict(goal=task,**references))
    scene.matter(offered,[(n,True) for n in questions])
    log("imagine",dict(subject=offered))
    for title,(value,raw) in zip(questions,reports,strict=True):
        scene.measure(offered,title,bool(value),"local recheck",raw)
    decision = scene.assess(offered)
    log("check",dict(result=decision))
    result = dict(state="verified exercise"if decision["satisfied"]else"hold",
                  passed=decision["satisfied"],checks=[dict(name=k,passed=bool(v))
                    for k,(v,_) in zip(questions,reports,strict=True)],permission=None,external_changes=0)
    scene.relate("integration verdict","choice",result,dict(proposal=offered))
    log("decide",result)
    outputs = {"chain.json":canonical(data)}
    if decision["satisfied"]:
        outputs.update(bundle)
        log("render",dict(outputs={a:digest(b)for a,b in bundle.items()},live_write=False),
            blobs=list(bundle.values()))
    log("remember",dict(principle="All component claims remain scoped to this exercise."))
    log("reflect",dict(open=["Unseen inputs","Arbitrary repositories","Human preference","Live deployment"]))
    record = scene.publish()
    Scene.verify(record)
    outputs["world.json"] = canonical(record)
    hashes = {k:digest(x) for k,x in outputs.items()}
    log("finish",dict(artifacts=hashes,external_changes=0),blobs=[outputs["chain.json"],outputs["world.json"]])
    return Outcome(dict(episode=eid,project=name,checkpoint=history.tip,artifacts=hashes,decision=result,
                  sources=receipts,scope="controlled end-to-end exercise",model=actor),
                  [e for e in history.events if e.get("episode")==eid],outputs,
                  dict(total=round(1000*(time.perf_counter()-clock),3)))


def run(history, *, visuals=True, save_to=None, notify=None):
    """Run on a new project identity in an existing history, never in the inspected project."""
    started = time.monotonic()
    name = "Voyage-"+key([history.tip,"integration tour"])[:12]
    project = specimen(name)
    if save_to is not None:
        root = Path(save_to)
        root.mkdir(parents=True,exist_ok=False)
    else:
        build = HOME/"build"
        build.mkdir(exist_ok=True)
        require(build.resolve().parent==HOME, "Output must remain local")
        root = Path(tempfile.mkdtemp(prefix="tour-",dir=build))
    runs = {}
    diary = []
    position = history.tip
    agent = Engineer()
    def keep(label,result):
        origin = history.confirm(result)
        record = dict(label=label,scope=origin,profile=profile(history,name),ms=result.times["total"])
        result.export(root/label)
        diary.append(record)
        runs[label]=result
        if notify:notify(label,result)
        return result

    base = Settings(budget=420,practice=0,dream_steps=2)
    first = keep("start",agent.work(history,project,BRIEF,base,protected=PROTECTED))
    require(first.brief["decision"]["chosen"],"First hypothesis was held")
    keep("challenge",rethink(history,project,agent))
    goals = replace(base,practice=None,documents=(DOCUMENT,))
    second = keep("revise",agent.work(history,project,BRIEF,goals,protected=PROTECTED))
    require(second.brief["decision"]["chosen"],"No revised proposal. This run remains incomplete.")
    keep("recheck",rethink(history,project,agent))
    consequence,files = compose(history,project,second,"ferry/invoice.py","invoice",ITEMS)
    value = consequence["observations"][0]["observed"]
    context = dict(project=name,origin=second.brief["checkpoint"],composed=key(consequence))
    keep("budget",save_experiment(history,project=name,payload=value,context=context,budget=260))
    delivery = {}
    for version in ("ordinary","unique"):
        case = keep(version,save_experiment(history,version,project=name,payload=value,context=context))
        delivery[version] = registered(history,case,context,value)
    earlier = history.tip
    old = history.recall(name,"dynamics")
    # Keep a reversible branch in the evidence and remove it from active memory.
    counterfactual = save_experiment(history,"ordinary",project=name,payload=value,context=context)
    counterfactual.export(root/"alternative")
    before = key(history.recall(name,"dynamics"))
    require(before != key(old), "No difference to roll back")
    recovered = history.rollback(earlier)
    recovery = dict(restore=recovered,alternative=counterfactual.brief["checkpoint"],original=earlier,
        expected=key(old),different=before,after=key(history.recall(name,"dynamics")),
        agrees=key(old)==key(history.recall(name,"dynamics")) and not history.present(counterfactual.brief["checkpoint"]))
    data = dict(invoice=consequence,delivery=delivery,restore=recovery)
    if visuals:
        from .studio import design,Page
        amount = delivery["unique"]["cents"]
        sentence = (f"Seven minutes at the quay. Three on the clock. The fare is {amount} cents. "
                    "One entry, even if the signal goes out.")
        data["copy"] = sentence
        page = Page(brand="Lowwater",headline="Time on the tide",copy=sentence,issue="Crossing 01   /   North Sea")
        request = "An editorial maritime cover with a distinct visual direction."
        context = dict(binding=key(delivery),measured=amount,origin=runs["unique"].brief["checkpoint"])
        batch = keep("cover",design(history,name,request,page,count=4,mind=agent.mind,context=context))
        pick = batch.brief["decision"]["selected"]
        require(pick is not None,"No eligible visual choice")
        alt = next((i for i,v in enumerate(batch.brief["observations"])
                    if v["observed"]["within_bounds"] and i!=pick),None)
        require(alt is not None,"No alternative passed the layout checks")
        keep("direction",edition(history,batch,name,agent.mind,request,alt,context))
        keep("expire",edition(history,batch,name,agent.mind,request,None,context))
    final = keep("joined",check_run(history,name,project,data,runs,files,visuals))
    audit = history.audit()
    status = dict(project=name,journey=diary,verdict=final.brief["decision"],begin=position,
                  audit=audit,visuals=visuals,source=project.summary(),elapsed=round(time.monotonic()-started,3),
                  script=dict(request=BRIEF,document=DOCUMENT,notes=NOTES,protected=PROTECTED,
                        fixture_results=EXPECTED,source="Included exercise with explicit order and a scripted override"),
                  limits=["Scripted order and goal", "Only the named project behaviors were measured",
                          "Preview only", "No human preference observation", "No large training run"])
    save(root/"tour.json",status)
    atomic(root/"notes.md",NOTES.encode())
    return root,status


def verify(root,history):
    root=Path(root)
    manifest=read(root/"tour.json")
    for record in manifest["journey"]:
        location=root/record["label"]
        local=read(location/"summary.json")
        result=Outcome(local,[],{k:(location/k).read_bytes() for k in record["scope"]["artifacts"]},{})
        require(history.confirm(result)==record["scope"],"The checkpoint or its output changed")
    return dict(decisions=len(manifest["journey"]),head=manifest["audit"]["head"],
                current=history.audit()["head"],project=manifest["project"])
