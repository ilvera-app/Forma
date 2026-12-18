"""One exposed question per named task. Hide every later answer until all choices are written."""
from __future__ import annotations

import sys
import time
from collections import Counter,defaultdict
import numpy as np

from .freeze import *
from forma.mind import Mind
from forma.train import Comparison
from forma.transfer import Library,exposure,phrase,axes,latent,normalized,operation
from forma.concepts import Term,execute,kind,same
from forma.imagine import Situation,propose
from forma.intent import Goal,public_examples
from forma.paths import canonical,digest
from forma.python_edge import definition
from forma.world import Scene
from forma.deliberate import register,imagine
from forma.taste import Panel
from forma.targets import guest,Unit
from forma.project import Project

PUBLIC=DATA/"problems.json"
ANSWERS=DATA/"reserved"/"later.json"


def separate():
    frozen()
    from forma.experience import tasks
    public=[]
    withheld=[]
    all_cases=tasks()
    split=read(SAMPLES/"tasks.json")
    require(split==[dict(id=t["id"],group=key(t["group"]),eligible=t["eligible"],split=t["split"])for t in all_cases],
            "Task partition mismatch")
    for t in all_cases:
        if t["split"]!="transfer":
            continue
        if t["eligible"]:
            text=t["prompt"]
            # Reject any assertion-bearing prompt line. Only the two public cases can be observed as outcomes.
            clean="\n".join(line for line in text.splitlines() if not list(public_examples(line)))
            public.append(dict(id=t["id"],prompt=clean or "Implement this behavior",name=t["name"],
                               rows=t["rows"][:2]))
            withheld.append(dict(id=t["id"],group=key(t["group"]),later=t["rows"][2:],unsupported=False))
        else:
            withheld.append(dict(id=t["id"],group=key(t["group"]),later=[],unsupported=True))
    require(len(public)==161 and len(withheld)==215,"Changed population")
    seal(PUBLIC,public)
    seal(ANSWERS,withheld)
    seal(DATA/"assignment.json",dict(public=sha(PUBLIC),reserved=sha(ANSWERS),lock=sha(LOCK)))
    print("available",len(public),"all",len(withheld))


class Removed:
    def __init__(self):
        self.base=Mind()
        self.identity=key([self.base.identity,"ablated neighbors"])

    def read(self,kind,observations,**kw):
        return self.base.read(kind,observations,no_context=True)

    @property
    def total_rows(self):
        return self.base.total_rows


def for_model(brain):
    """Reuse the same portable recipes, refit their representation with the control's coordinates."""
    lib=Library()
    if lib.meta["model"]==brain.identity:
        return lib
    # The control receives the exact same public training input-output experience as the main model.
    # This file contains only training examples, exported in its own preparation step.
    fit_data=read(DATA/"training-vocabulary.json")
    measured=np.stack([exposure(Situation(fit_data[r["ancestry"]]),brain)for r in lib.records])
    ops=np.stack([operation(Term.read(r["relation"]))for r in lib.records])
    lib.data.update(measurements=measured,**axes(measured,ops))
    lib.raw=normalized((measured-lib.data["mean"])*lib.data["inverse"])
    lib.embeddings=latent(measured,lib.data)
    lib.meta["model"]=brain.identity
    return lib


def training():
    from forma.experience import tasks
    lib=Library()
    allowed={r["ancestry"]for r in lib.records}
    rows={"mbpp/fit/"+str(t["id"]):t["rows"]for t in tasks()if t["split"]=="fit"and t["eligible"]}
    seal(DATA/"training-vocabulary.json",{k:rows[k]for k in sorted(allowed)})


def goal(item):
    return Goal(item["name"],"proposed/"+item["name"]+".py",
            tuple(f"x{i}"for i in range(len(item["rows"][0][0]))),item["rows"],[{"kind":"public"}]*2,assisted=True)


class ControlLibrary:
    def suggest(self,*args,**kwargs):
        return [],[]


def choose(task,brain,lib,panel,mode):
    g=goal(task)
    scope="cold"
    control=dict(attempts=320,exploration=.5,verify=.5,innovation=.35)
    verbal=None if mode in ("nonverbal","no_memory","one","random","literal") else phrase(task["prompt"])
    if mode=="one":
        sit=Situation(g.examples)
        result=propose(brain,sit,budget=320,depth=1,width=17,method="literal")
        plans=[]
        for p in result.matches:
            try:
                definition(g.name,g.names,p.t)
                plans.append(p.t)
            except ValueError:
                continue
        plans=plans[:6]
    else:
        library=ControlLibrary() if mode in ("literal","random","no_memory")else lib
        purpose=mode if mode in ("random","literal","no_taste","no_memory")else "shared"
        board=imagine(g,brain,library,None,task["prompt"],verbal,control,scope,panel,None,[],
                      purpose,maximum=6)
        result=board.search
        scene=Scene("independent",str(task["id"]),g.identity,brain.identity)
        brief=scene.relate("request","source",dict(text=task["prompt"]))
        if mode not in ("random","literal"):
            register(scene,brief,board)
        plans=[p.term for p in board.options]
    return dict(id=task["id"],name=g.name,names=g.names,visible=key(g.examples),
                program=definition(g.name,g.names,plans[0])if plans else None,plans=[t.code for t in plans],
                evaluated=result.evaluated,considered=result.offered,stop=result.reason,wrongly_assured=False)


def predict(mode):
    frozen()
    require(mode in MODES,"Unknown method")
    brain=Comparison(mode) if mode in ("local","separate")else Removed()if mode=="no_context"else Mind()
    lib=for_model(brain)
    panel=Panel.from_model("code")
    sample=read(PUBLIC)
    require(sha(PUBLIC)==read(DATA/"assignment.json")["public"],"Changed assignments")
    started=time.perf_counter()
    answers=[]
    for j,item in enumerate(sample):
        t=time.perf_counter()
        result=choose(item,brain,lib,panel,mode)
        result["ms"]=1000*(time.perf_counter()-t)
        answers.append(result)
    dest=DATA/f"program-{mode}.json"
    save(dest,dict(public=sha(PUBLIC),script=sha(__file__),mode=mode,answers=answers,
                   lock=frozen(),model=brain.identity,seconds=time.perf_counter()-started))
    print(mode,"proposed",sum(a["program"] is not None for a in answers),round(time.perf_counter()-started,1),flush=True)


def through_history():
    from forma.engine import Engineer,Settings
    from forma.history import History
    frozen()
    system=Engineer()
    responses=[]
    started=time.perf_counter()
    for j,item in enumerate(read(PUBLIC)):
        g=goal(item)
        task_id=str(item["id"])
        project=Project.from_text("task-"+task_id,{"README.md":item["prompt"]})
        # Distinct episode and history, no previous solved task, no teacher and no future rows.
        dest=DATA/"journal"/(task_id+".sqlite")
        if dest.exists() and dest.stat().st_size>0:
            with History(dest) as h:
                h.recover()
                require(h.current is None,"Use a new folder for an additional full run")
        with History(dest) as h:
            extra=[dict(name=g.name,parameters=list(g.names),examples=g.examples)]
            result=system.live(h,project,item["prompt"],Settings(new=True,budget=320,dream_steps=1),
                                 supplied=extra,person="public")
            verdict=result.brief["decision"]
            selected=verdict["chosen"]
            seen=[]
            if selected:
                chosen,=selected["targets"]
                seen=[chosen["relation"]]
            audit=h.audit()
            responses.append(dict(id=item["id"],name=g.name,names=g.names,visible=key(g.examples),
              program=chosen["program"]if selected else None,plans=seen,decision=verdict["status"],
              evaluated=result.brief["totals"]["evaluated"],ms=result.times["total"],timing=result.times,
              journal=audit["head"],asserted_general=verdict["general_correctness"]!="unknown",
              binary=bool(result.brief["targets"] and result.brief["targets"][0]["wasm"]["equivalent"])))
        if (j+1)%25==0:
            print("through history",j+1,round(time.perf_counter()-started,1),flush=True)
    save(DATA/"program-complete.json",dict(public=sha(PUBLIC),script=sha(__file__),mode="complete",answers=responses,
                   lock=frozen(),model=system.mind.identity,seconds=time.perf_counter()-started))
    print("full",len(responses),round(time.perf_counter()-started,1),flush=True)

def submitted():
    paths={k:DATA/f"program-{k}.json" for k in [*MODES,"complete"]}
    require(all(p.exists()for p in paths.values()),"Wait for all methods before opening performance")
    for mode,path in paths.items():
        doc=read(path)
        require(doc["lock"]==sha(LOCK) and doc["public"]==sha(PUBLIC)and doc["mode"]==mode and
                doc["script"]==sha(__file__),"Inconsistent submissions")
    seal(DATA/"program-forecasts.json",{k:sha(p)for k,p in paths.items()})
    return paths


def judge():
    lock=frozen()
    paths=submitted()
    require(sha(ANSWERS)==read(DATA/"assignment.json")["reserved"],"Answer seal changed")
    bodies={r["id"]:r["later"]for r in read(ANSWERS)if not r["unsupported"]}
    public=read(PUBLIC)
    jobs={}
    indexes={}
    for mode,path in paths.items():
        doc=read(path)
        for task,r in zip(public,doc["answers"],strict=True):
            i=r["id"]
            require(i==task["id"]and r["visible"]==key(task["rows"]),"Mismatched situation")
            if r["plans"]:
                t=Term.read(r["plans"][0])
                u=Unit(r["name"],r["names"],t,[a for a,y in [*task["rows"],*bodies[i]]])
                require(r["program"]==u.text(),"Changed output")
                jobs[u.receipt()]=u
                indexes[(mode,i)]=u.receipt()
    values={}
    costs=[]
    worker=guest()
    def observe(group):
        units=[jobs[j]for j in group]
        try:
            replies,receipt=worker.evaluate(units)
        except (ValueError,TypeError):
            if len(group)<=1:raise
            replies=[None]*len(group)
            receipt=dict(state="batch too large",seconds=0.)
        costs.append(receipt["seconds"])
        if receipt["state"]!="ran" and len(group)>1:
            observe(group[:len(group)//2])
            observe(group[len(group)//2:])
        else:
            for j,response in zip(group,replies,strict=True):
                values[j]=response
    order=list(jobs)
    for i in range(0,len(order),30):
        observe(order[i:i+30])
    metrics={}
    details={}
    def success(result,rows):
        return bool(result is not None and all(same(v,y)for v,(_,y)in zip(result,rows,strict=True)))
    for mode,path in paths.items():
        table=[]
        declared=read(path)
        for item,answer in zip(public,declared["answers"],strict=True):
            task=item["id"]
            record=dict(id=task,attempted=bool(answer["program"]),ms=answer["ms"],evaluated=answer["evaluated"],
                        solved=False,any_top=False,run=False)
            if record["attempted"]:
                unit=jobs[indexes[(mode,task)]]
                raw=values[indexes[(mode,task)]]
                full=[*item["rows"],*bodies[task]]
                s=success(raw,full)
                matches=[success(execute(Term.read(t),unit.inputs),full)for t in answer["plans"]]
                record.update(solved=s,any_top=any(matches),run=raw is not None,concept=matches[0],
                           selected=unit.term.identity,complexity=unit.term.size)
            table.append(record)
        counts={k:sum(r[k]for r in table)for k in ("solved","attempted","any_top","run")}
        stats=dict(**counts,false=counts["attempted"]-counts["solved"],eligible=len(table),
                unsupported=len(read(ANSWERS))-len(table),all_tasks=len(read(ANSWERS)),
                timing_ms=np.percentile([r["ms"]for r in table],[50,95]).tolist(),
                assessments=int(sum(r["evaluated"]for r in table)),seconds=declared["seconds"],
                gaps=sum(r["solved"]!=r.get("concept",False)for r in table))
        if mode=="complete":
            stats["binary"]=sum(t["binary"]for t in declared["answers"])
            stats["overclaims"]=sum(t["asserted_general"]for t in declared["answers"])
        metrics[mode]=stats
        details[mode]=table
        print(mode,counts,"p50",round(stats["timing_ms"][0],1))
    stamp("programs",dict(summary=metrics,records=details,distinct_program_calls=len(order),
                           guest_seconds=sum(costs),guest_startup=worker.startup),paths)


if __name__=="__main__":
    for job in sys.argv[1:]:
        if job=="split":
            separate()
            training()
        elif job=="through":
            through_history()
        elif job=="judge":
            judge()
        else:
            predict(job)
