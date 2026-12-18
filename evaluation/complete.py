"""Preserve all runtime errors as failed observations. Same input and decision path as programs.py."""
from .programs import *
from . import programs


def run():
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
        dest=DATA/"full-coverage"/(task_id+".sqlite")
        if dest.exists() and dest.stat().st_size>0:
            with History(dest) as h:
                h.recover()
                require(h.current is None,"Use a new folder for an additional full run")
        with History(dest) as h:
            before=time.perf_counter()
            extra=[dict(name=g.name,parameters=list(g.names),examples=g.examples)]
            try:
                result=system.live(h,project,item["prompt"],Settings(new=True,budget=320,dream_steps=1),
                                     supplied=extra,person="public")
            except Exception as error:
                # Any runtime exception is a failed attempt. Preserve the point of failure and restore.
                failure=dict(stage=h.current["phase"] if h.current else "start",type=type(error).__name__,
                             message=str(error)[:240],trace=h.tip)
                h.recover()
                responses.append(dict(id=item["id"],name=g.name,names=g.names,visible=key(g.examples),
                    program=None,plans=[],decision="runtime error",evaluated=0,ms=1000*(time.perf_counter()-before),
                    journal=h.tip,asserted_general=False,binary=False,error=failure))
                continue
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
    save(DATA/"program-complete.json",dict(public=sha(PUBLIC),script=sha(programs.__file__),runner=sha(__file__),mode="complete",answers=responses,
                   lock=frozen(),model=system.mind.identity,seconds=time.perf_counter()-started))
    print("full",len(responses),round(time.perf_counter()-started,1),flush=True)


if __name__=="__main__":
    run()
