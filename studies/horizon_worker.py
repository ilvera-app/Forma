"""No access to reference bodies, changed paths or test outcomes through this interface."""
from .horizon_assess import *
from forma.horizon_policy import Policy
from forma.horizon_project import GuidedProject
from forma.project import Project
from forma.adaptive_engine import AdaptiveEngineer, Engineer, Settings
from forma.adaptive import Adaptive
from forma.operations import Retriever
from forma.history import History
import ast, warnings


def application(system,job,visible):
    prompt=job["brief"]
    sig=job["signature"]
    name=job["name"]
    scope=GuidedProject if system.__class__ is AdaptiveEngineer else Project
    project=scope.from_text("routine",{"README.md":prompt})
    if scope is GuidedProject:project.policy=system.library.student.policy
    example=[dict(name=name,parameters=sig,examples=visible)]
    with tempfile.TemporaryDirectory()as d:
        with History(Path(d)/"fresh.sqlite")as h:
            r=system.live(h,project,prompt,Settings(new=True,budget=320,parallel=1,dream_steps=1),
                            supplied=example,person="public")
            verdict=r.brief["decision"]
            choice=verdict.get("chosen")
            submitted=None
            if choice:
                target,=choice["targets"]
                submitted=target["program"]
                require(any(isinstance(f,ast.FunctionDef)and f.name==name for f in ast.parse(submitted).body),
                        "Mismatched function name")
            return dict(reason=verdict["status"],code=submitted,patch=r.files.get("proposal.patch",b"").decode(),
                 evaluated=r.brief["totals"]["evaluated"],extra=r.brief.get("additional_programs_evaluated",0),
                 trace=r.brief.get("adaptive_search",[]),journal=h.audit()["head"])


def worker(weights):
    warnings.simplefilter("ignore")
    config=json.loads(input())
    policy=Policy(weights)
    if config["kind"]=="diagnosis":
        from forma.horizon_repair import Diagnosis
        models={"trained":Diagnosis(config["index"],policy),"prior":Diagnosis(config["index"])}
    elif config["kind"]=="repair":
        trained=Retriever(config["index"],policy)
        original=Retriever(config["index"])
    else:
        systems={"original":Engineer(),"adaptive":AdaptiveEngineer(),"integrated":AdaptiveEngineer(policy)}
        isolated=Adaptive(policy=policy)
    for line in sys.stdin:
        d=json.loads(line)
        start=time.perf_counter_ns()
        try:
            visible=d["visible"]
            job=d["job"]
            arm=d["arm"]
            if config["kind"]=="diagnosis":
                result=models[arm].solve(**job,rows=visible)
            elif config["kind"]=="repair":
                result=(original if arm=="original" else trained).solve(job,visible,
                    "adaptive" if arm in ("original","trained")else arm)
            elif arm=="solver":
                result=isolated.solve(job["brief"],visible)
            else:result=application(systems[arm],job,visible)
            result.update(observed=key(visible),elapsed=time.perf_counter_ns()-start)
            output=canonical(result)
        except Exception as e:
            output=canonical(dict(code=None,error=type(e).__name__+" "+str(e)[:160],elapsed=time.perf_counter_ns()-start))
        print(output.decode(),flush=True)


if __name__=="__main__":
    ready()
    worker(WEIGHTS)
