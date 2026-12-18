"""A local, bounded workbench. Run python -B -m forma --help."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .engine import Engineer,Settings
from .history import History,Conflict,Missing
from .intent import signed
from .life import rethink,episode
from .mind import Mind
from .joint import Joint
from .paths import HOME,STATE,MODELS,component_name,read,sha,key,save,require
from .project import Project
from .walkthrough import EXAMPLE,example


def arguments():
    parser=argparse.ArgumentParser(description="Forma · learn and review in a local preview")
    parser.add_argument("--history",default="desk",help="Local history name")
    parser.add_argument("--separate",action="store_true",help="Use a new empty lineage instead of the earlier connected one")
    sub=parser.add_subparsers(dest="action",required=True)
    def experiment(p):
        p.add_argument("--budget",type=int,default=420,help="Maximum plan evaluations per goal")
        p.add_argument("--practice",type=int,choices=range(4),help="Run one student versus judge trial")
        p.add_argument("--think",type=int,default=2,help="Imagined interventions after checking")
        p.add_argument("--serial",action="store_true")
        p.add_argument("--language",choices=("full","off","receipt"),default="full")
        p.add_argument("--direct",action="append",default=[],help="Temporary choice, name=shortest, name=closest or name=concept-id")
        p.add_argument("--require",action="append",default=[],help="Require an emitted Python operation by symbol")
        p.add_argument("--avoid",action="append",default=[],help="Disallow an emitted Python operation by symbol")
    demo=sub.add_parser("demo",help="Run the included two-change fixture")
    experiment(demo)
    plan=sub.add_parser("plan",help="Examine a request in a project and attempt a checked change")
    plan.add_argument("root",type=Path)
    plan.add_argument("request",help="Text, optionally with assertion or call -> result lines")
    plan.add_argument("--project",help="Stable project identifier across versions")
    plan.add_argument("--person",default="owner")
    plan.add_argument("--name",action="append",default=[],help="Named role in the brief, up to three")
    plan.add_argument("--protect",action="append",default=[],help="Keep a file read-only within the preview")
    plan.add_argument("--new",action="store_true",help="Allow a new module within the preview")
    plan.add_argument("--examples",type=Path,help="Optional additional public behaviors in JSON")
    experiment(plan)
    repeat=sub.add_parser("follow",help="Infer an edit from one observed change and check other locations")
    repeat.add_argument("root",type=Path)
    repeat.add_argument("path",help="Project-relative source containing the original line")
    repeat.add_argument("revised",type=Path,help="The corresponding version containing one changed line")
    repeat.add_argument("--project")
    repeat.add_argument("--protect",action="append",default=[])
    repeat.add_argument("--count",type=int,default=4)
    f=sub.add_parser("focus",help="Rank source files for a request without proposing edits")
    f.add_argument("root",type=Path)
    f.add_argument("request")
    f.add_argument("--count",type=int,default=5)
    intent=sub.add_parser("read",help="See provisional action bindings")
    intent.add_argument("words")
    intent.add_argument("--name",action="append",default=[])
    intent.add_argument("--receipt",action="store_true")
    review=sub.add_parser("compare",help="Review alternatives in the same project history")
    review.add_argument("domain",choices=("visual","code","writing"))
    review.add_argument("request")
    review.add_argument("items",nargs="+",type=Path)
    review.add_argument("--project",required=True)
    review.add_argument("--person",default="owner")
    review.add_argument("--choose",type=int,help="Index starting at 1 for this one decision")
    sketches=sub.add_parser("design",help="Create, render and reconsider a series of cover designs")
    sketches.add_argument("--count",type=int,default=4)
    sketches.add_argument("--project",default="Lowwater")
    sketches.add_argument("--seed",type=int,default=217)
    sketches.add_argument("--headline",default="Time on the tide")
    sketches.add_argument("--choose",type=int)
    life=sub.add_parser("reflect",help="Investigate a previous proposal for a bounded number of steps")
    life.add_argument("root",type=Path,nargs="?",default=EXAMPLE)
    life.add_argument("--project")
    life.add_argument("--steps",type=int,default=4)
    life.add_argument("--cycles",type=int,default=1)
    life.add_argument("--practice",type=int,choices=range(4))
    sub.add_parser("audit",help="Reopen and verify the event chain and its evidence")
    sub.add_parser("recover",help="Restore the earlier complete view after interruption")
    restore=sub.add_parser("restore",help="Return to an earlier complete checkpoint in this history")
    restore.add_argument("version")
    trace=sub.add_parser("trace",help="Show the last complete decision or a specific checkpoint")
    trace.add_argument("--version")
    return parser.parse_args()


def project_name(a):
    path=a.root.resolve()
    return a.project or ("Ferry" if path==EXAMPLE.resolve() else path.name+"."+key(str(path))[:12])


def printable(obj):
    print(json.dumps(obj,indent=2,ensure_ascii=True))


def show(result):
    info=result.brief
    folder=HOME/"build"/info["episode"][:16]
    result.export(folder)
    decision=info["decision"]
    if "alternatives"in decision and "example"in info:
        print("Forma ·",decision["status"])
        for item in decision["alternatives"]:
            print("  ",item["path"],"line",item["index"],"·",item["new"].strip())
        print("  No project was edited. Behavior remains untested.")
    elif "status"in decision:
        selected=decision["chosen"]
        print("Forma ·",decision["status"])
        for r in decision.get("reasons",[]):
            print("  ",r)
        if selected:
            for t in selected["targets"]:
                print("  ",t["path"],"·",t["program"].splitlines()[-1].strip())
            print("  Preview only. General correctness and prose coverage are open.")
        if info.get("forecast",{}).get("priority"):
            print("  Next question ·",info["forecast"]["priority"][0]["question"])
        if info.get("practice"):
            print("  Practice ·",info["practice"]["outcome"]["decision"])
    elif "own"in decision:
        print("Recommendation",None if decision["own"] is None else decision["own"]+1)
        print("Selected",None if decision["selected"] is None else decision["selected"]+1)
    else:
        print("Reflection ·",decision["reason"])
    print("Checkpoint",info["checkpoint"])
    print(folder)


def main(a):
    if a.action=="focus":
        p=Project.scan(a.root)
        rows,_=p.focus(a.request,Joint(),a.count)
        printable(dict(summary=p.summary(),candidates=rows))
        return
    if a.action=="read":
        printable(signed(a.words,a.name,mode="receipt"if a.receipt else"full"))
        return
    name=component_name(a.history)
    history=STATE/"histories"/(name+".sqlite")
    if a.action in ("audit","trace","recover","restore","reflect"):
        require(history.exists(),"No such history")
    with History(history,inherit=not a.separate)as db:
        if a.action=="audit":
            printable(db.audit())
            return
        if a.action=="trace":
            scope,events=episode(db,a.version)
            printable(dict(episode=scope,decision=events["decide"],finish=events["finish"]))
            return
        if a.action=="restore":
            print(db.rollback(a.version))
            return
        if a.action=="recover":
            print(db.recover())
            return
        if a.action in ("plan","demo"):
            direction=dict(v.split("=",1)for v in a.direct)
            settings=Settings(budget=a.budget,practice=a.practice,dream_steps=a.think,
                               require_ops=tuple(a.require),forbid_ops=tuple(a.avoid),
                               parallel=1 if a.serial else 3,language=a.language,new=getattr(a,"new",False))
            engine=Engineer()
            if a.action=="demo":
                show(example(engine,db,settings,direction=direction))
            else:
                p=Project.scan(a.root,project_name(a))
                show(engine.live(db,p,a.request,settings,names=a.name,direction=direction,person=a.person,
                     protected=a.protect,supplied=read(a.examples)if a.examples else (),
                     rescan=lambda:Project.scan(a.root,p.name,p)))
        elif a.action=="follow":
            from .revise import demonstration,follow
            from .project import sensible
            p=Project.scan(a.root,project_name(a))
            require(sensible(a.revised.name)and not a.revised.is_symlink()and a.revised.stat().st_size<=512*1024,
                    "Example outside source limits")
            seed=demonstration(p,a.path,a.revised.read_bytes().decode())
            show(follow(db,p,seed,protected=a.protect,limit=a.count,
                        rescan=lambda:Project.scan(a.root,p.name,p)))
        elif a.action in ("compare","design"):
            choice=None if a.choose is None else a.choose-1
            if a.action=="design":
                from .studio import design,Page
                show(design(db,project=a.project,count=a.count,seed=a.seed,mind=Joint(),
                            page=Page(headline=a.headline),direction=choice))
            else:
                from .review import compare,Artifact
                from .project import sensible
                require(all(sensible(i.name) and not i.is_symlink() and i.stat().st_size<16*1024**2 for i in a.items),
                        "Unavailable artifact")
                items=[Artifact(i.name,i.read_bytes())for i in a.items]
                show(compare(db,a.project,a.domain,a.request,items,person=a.person,direction=choice,mind=Joint()))
        elif a.action=="reflect":
            engine=Engineer()
            require(1<=a.cycles<=12,"Maximum twelve foreground cycles")
            for j in range(a.cycles):
                p=Project.scan(a.root,project_name(a))
                show(rethink(db,p,engine,a.steps,a.practice if j==0 else None))


if __name__=="__main__":
    try:
        main(arguments())
    except (ValueError,TypeError,KeyError,Conflict,Missing,OSError)as error:
        print(f"Stopped · {error}",file=sys.stderr)
        sys.exit(2)
