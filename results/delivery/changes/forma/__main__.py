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
        p.add_argument("--experimental-signals",action="store_true",help="Allow affect to vary the programming budget")
        p.add_argument("--language",choices=("full","off","receipt"),default="full")
        p.add_argument("--direct",action="append",default=[],help="Temporary choice, name=shortest, name=closest or name=concept-id")
        p.add_argument("--require",action="append",default=[],help="Require an emitted Python operation by symbol")
        p.add_argument("--avoid",action="append",default=[],help="Disallow an emitted Python operation by symbol")
    demo=sub.add_parser("demo",help="Run the included two-change fixture")
    experiment(demo)
    scan=sub.add_parser("sweep",help="Find Python examples that disagree with their functions and try local repairs")
    scan.add_argument("root",type=Path)
    scan.add_argument("--project")
    scan.add_argument("--inspect",action="store_true",help="Report discrepancies without proposing repairs")
    scan.add_argument("--protect",action="append",default=[])
    scan.add_argument("--limit",type=int,default=4,help="Maximum distinct files to attempt")
    scan.add_argument("--edits",type=int,default=64,help="Proposal cap for each routine")
    scan.add_argument("--workers",type=int,default=2)
    scan.add_argument("--fresh",action="store_true",help="Repeat every measurement without using an earlier report")
    scan.add_argument("--learn-state",type=int,default=0,metavar="COUNT",
                      help="Learn from up to 12 existing integer-sequence routines in isolated experiments")
    scan.add_argument("--discover",action="store_true",help="After a missed repair, infer a relation from internal values")
    scan.add_argument("--learned-edits",action="store_true",help="Try the alternative learned human change prior")
    tour=sub.add_parser("tour",help="Run the connected billing, retry and design exercise")
    tour.add_argument("--plain",action="store_true",help="Skip rendering and testing cover alternatives")
    retry=sub.add_parser("retry",help="Learn when to retry a lost save using a disposable SQLite exercise")
    retry.add_argument("--version",choices=("ordinary","unique","both"),default="both")
    retry.add_argument("--mode",choices=("confirmed","without-read","offline","publish"),default="confirmed")
    retry.add_argument("--observations",type=int,default=1400)
    retry.add_argument("--checks",type=int,default=256)
    plan=sub.add_parser("plan",aliases=["work","repair","pursue"],help="Read a project and attempt an isolated change")
    plan.add_argument("--edits",type=int,default=64,help="Candidate edit cap for control-flow repair")
    plan.add_argument("--direct-tests-only",action="store_true",help="Skip backward reasoning from caller tests during pursue")
    plan.add_argument("--quantities",action="store_true",help="Experimentally fit small integer combinations. Behavior outside the examples can differ.")
    plan.add_argument("--patterns",choices=["auto","off","effects","types"],default="auto",
                      help="Combine measured operations. Auto only changes a second attempt during pursue")
    plan.add_argument("--decompose",choices=["ordered","learned","off"],default="off",
                      help="Reserve part of the ordinary proposal budget to combine partial explanations")
    plan.add_argument("--discover",action="store_true",help="After a missed repair, infer a relation from internal values")
    plan.add_argument("--learned-edits",action="store_true",help="Try the alternative learned human change prior")
    plan.add_argument("root",type=Path)
    plan.add_argument("request",help="Text, optionally with assertion or call -> result lines")
    plan.add_argument("--project",help="Stable project identifier across versions")
    plan.add_argument("--person",default="owner")
    plan.add_argument("--name",action="append",default=[],help="Named role in the brief, up to three")
    plan.add_argument("--protect",action="append",default=[],help="Keep a file read-only within the preview")
    plan.add_argument("--new",action="store_true",help="Allow a new module within the preview")
    plan.add_argument("--examples",type=Path,help="Optional additional public behaviors in JSON")
    plan.add_argument("--document",action="append",default=[],
                      help="Also require recognized examples in this project-relative document")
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
    sketches.add_argument("--brief",default="An editorial maritime cover with a distinct visual direction.")
    sketches.add_argument("--brand",default="Lowwater")
    sketches.add_argument("--copy")
    sketches.add_argument("--issue")
    sketches.add_argument("--art",choices=("soundings","horizon","crossing","orbit"))
    sketches.add_argument("--layout",choices=("stack","cover","spread"))
    sketches.add_argument("--tone",choices=("light","dark"))
    sketches.add_argument("--type",choices=("serif","sans"))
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
    folder=result.export()
    decision=info["decision"]
    if info.get("study")=="partner":
        print("Forma ·",decision["status"])
        for moment in info["attempts"]:
            print(" ",moment["stage"],"·",moment["status"])
        print(" ",info["observations"],"observations replayed ·",info["documents"],"document examples checked ·",
              "sequence models learned",info["learning"])
        if info.get("derived"):
            witness=info["derived"]
            print("  From",witness["observed"],"caller examples ·",witness["unique"],"local results determined ·",
                  witness["unknown"],"unresolved")
        if decision["chosen"]:
            for name in sorted(result.files):
                if name.startswith("preview/"):print("  Preview ·",name[8:])
        for r in decision["reasons"]:print(" ",r)
        for q in info.get("alternatives",[])[:2]:
            if q["comparable"]:
                args=", ".join(repr(x)for x in q["arguments"])[:74]
                print("  Unsettled ·",q["name"]+"("+args+")", "· preview",repr(q["preview"])[:62],
                      "· alternative",repr(q["alternative"])[:62])
        if info["forecast"]["priority"]:
            print("  Next question ·",info["forecast"]["priority"][0]["question"])
        print("  No project files were modified. General correctness is open.")
    elif info.get("study")=="project inspection":
        print("Forma ·",decision["status"])
        print(" ",info["coverage"]["modules"],"modules ·","measured functions",info["coverage"]["executable"],"·",
             info["observed"]["observations"],"calls observed")
        if info.get("history",{}).get("restored"):
            print("  Reused",info["history"]["restored"],"previously measured function results")
        if info.get("learning"):
            u=info["learning"]
            print("  Kept",u["retained"],("sequence hypothesis from"if u["retained"]==1 else "sequence hypotheses from"),u["attempted"],
                  ("local experiment"if u["attempted"]==1 else "local experiments"))
            for c in u["claims"]:
                print(" ",c["name"],"·",c["calls"],"extra calls ·",
                     c["reason"]or f"{c['dimension']} state dimensions. Unseen behavior remains uncertain.")
        for r in info["detected"][:12]:
            print(" ",r["path"],r["name"],"·",r["reading"],str(r["example"])[:120])
        if decision["chosen"]:
            for change in decision["chosen"]["edits"]:
                print(" Preview ·",change["path"],"line",change["line"],change["old"],"→",change["new"])
        for r in decision["limitations"]:print(" ",r)
        print("  Only the recognized examples of isolated definitions were checked. No source was changed.")
    elif info.get("study")=="repair":
        print("Forma ·",decision["status"])
        if decision["chosen"]:
            change=decision["chosen"]
            print(" ",change["path"],"line",change["line"],"·",change["old"],"→",change["new"])
            print(" ",info["observed_calls"],"isolated calls matched. Source unchanged.")
        if decision.get("unresolved_example"):
            print("  Different predictions ·",decision["unresolved_example"]["input"])
        for r in decision["reasons"]:print(" ",r)
    elif info.get("study")=="dynamics":
        from .workload import readable
        print("Forma ·",decision["status"])
        study=info["acquisition"]
        print(" ",study["queries"],"experiments ·",len(study["counterexamples"]),"refutations")
        if info["checks"]:
            result=info["checks"]["new"]
            print(" ",study["models"][-1]["states"],"states ·",result["matches"],"of",result["tested"],"new traces")
        if decision["selected"]:
            print(" ",readable(decision["selected"]["plan"]))
        for r in decision["reasons"]:print(" ",r)
    elif "alternatives"in decision and "example"in info:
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
                lines=t["program"].splitlines()
                if len(lines)>2:
                    from .concepts import Term
                    from .motion import unpack
                    dims=[unpack(r.atom).width for r in Term.read(t["relation"]).parts()if r.name=="history"]
                    if not dims and any(v.name in ("accumulate","from_first")for v in Term.read(t["relation"]).parts()):dims=[1]
                    if dims:
                        print("  ",t["path"],"· generated loop ·",sum(dims),"learned state dimensions")
                        print("   ",next((s.strip()for s in lines if s.startswith("        ")and " = "in s),lines[-1].strip()))
                        continue
                print("  ",t["path"],"·",lines[-1].strip())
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
    with History.workspace(history,separate=a.separate)as db:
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
        if a.action=="sweep":
            from .sweep import SearchLimits
            p=Project.scan(a.root,project_name(a))
            show(Engineer().sweep(db,p,limits=SearchLimits(a.limit,a.edits,a.workers,a.inspect,learn_changes=a.learned_edits,discover=a.discover,fresh=a.fresh,study=a.learn_state),
                protected=a.protect,rescan=lambda:Project.scan(a.root,p.name,p)))
        elif a.action=="tour":
            from .tour import run,verify
            from .guide import render
            def progress(name,result):
                decision=result.brief["decision"]
                label=decision.get("status",decision.get("reason",decision.get("state","review")))
                print("  ",name,"·",label,flush=True)
            path,info=run(db,visuals=not a.plain,notify=progress)
            verify(path,db)
            print("Forma ·",info["verdict"]["state"],"·",len(info["verdict"]["checks"]),"checks")
            print(render(path)if info["verdict"]["passed"]else path)
        elif a.action=="retry":
            from .process import save_experiment
            from .workload import VERSIONS
            for version in (VERSIONS if a.version=="both"else [a.version]):
                print("SQLite ·",version)
                show(save_experiment(db,version,a.mode,budget=a.observations,trials=a.checks))
        elif a.action in ("plan","demo","work","repair","pursue"):
            direction=dict(v.split("=",1)for v in a.direct)
            settings=Settings(budget=a.budget,practice=a.practice,dream_steps=a.think,
                               documents=tuple(getattr(a,"document",())),
                               from_callers=not getattr(a,"direct_tests_only",False),
                               quantities=getattr(a,"quantities",False),patterns=getattr(a,"patterns","auto"),experimental_signals=a.experimental_signals,decompose=getattr(a,"decompose","off"),
                               learn_changes=getattr(a,"learned_edits",False),discover=getattr(a,"discover",False),
                               require_ops=tuple(a.require),forbid_ops=tuple(a.avoid),
                               parallel=1 if a.serial else 3,language=a.language,new=getattr(a,"new",False))
            engine=Engineer()
            if a.action=="demo":
                show(example(engine,db,settings,direction=direction))
            else:
                p=Project.scan(a.root,project_name(a))
                act=engine.pursue if a.action=="pursue"else engine.work
                show(act(db,p,a.request,settings,names=a.name,direction=direction,person=a.person,
                     force=a.action=="repair",repair_budget=a.edits,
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
                from .printshop import Direction
                page=Page(brand=a.brand,headline=a.headline,copy=a.copy or Page.copy,issue=a.issue or Page.issue)
                constraints=Direction(a.art,a.layout,a.tone,None if a.type is None else a.type=="serif")
                show(design(db,project=a.project,count=a.count,seed=a.seed,mind=Joint(),
                            page=page,direction=choice,brief=a.brief,constraints=constraints))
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
        if hasattr(sys.stdout,"reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8",errors="backslashreplace")
        main(arguments())
    except (ValueError,TypeError,KeyError,Conflict,Missing,OSError)as error:
        print(f"Stopped · {error}",file=sys.stderr)
        sys.exit(2)
