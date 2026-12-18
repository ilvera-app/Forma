"""Read-only adaptive project preview. Writes reports and patches only below Forma's separate build directory."""
from pathlib import Path
import tempfile,time,json,argparse
from .adaptive_engine import AdaptiveEngineer,Settings
from .horizon_project import GuidedProject as Project
from .history import History
from .paths import HOME,require,key,seal


def preview(root,request,protected=(),policy=None):
    start=time.perf_counter_ns()
    root=Path(root).resolve(strict=True)
    dest=(HOME/"build"/"horizon").resolve()
    require(not dest.is_relative_to(root),"Use a project outside the output directory's ancestors")
    proj=Project.scan(root)
    proj.policy=policy
    require(set(protected)<=set(proj.files),"Unknown protected file")
    dest.mkdir(exist_ok=True,parents=True)
    run=Path(tempfile.mkdtemp(dir=dest,prefix="preview-"))
    with History(run/"history.sqlite")as h:
        system=AdaptiveEngineer(policy)
        result=system.work(h,proj,request,Settings(budget=520),protected=tuple(protected))
        audit=h.audit()
    require(Project.scan(root).revision==proj.revision,"Source changed during preview")
    result.export(run/"result")
    record=dict(status=result.brief["decision"]["status"],source=proj.revision,
        session=audit["head"],cost=result.brief.get("additional_programs_evaluated",0),
        model=getattr(policy,"identity","base"),elapsed_ns=time.perf_counter_ns()-start,scope="preview only")
    seal(run/"record.json",record)
    return run,record


if __name__=="__main__":
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("project");args.add_argument("request")
    args.add_argument("--protect",action="append",default=[])
    args.add_argument("--weights")
    p=args.parse_args()
    policy=None
    if p.weights:
        from .horizon_policy import Policy
        policy=Policy(p.weights)
    run,info=preview(p.project,p.request,p.protect,policy)
    print(info["status"],run)
