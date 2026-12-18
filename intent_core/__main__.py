"""Compile an issue against a local Python project. Never edit it or import the project on the host."""
import argparse,sys,ast,base64,json,warnings
from pathlib import Path
from .agent import solve
from .algebra import decode,semantic
from .guest import validate
from .sources import *
from forma.paths import key,require


def load(root):
    root=root.resolve(strict=True)
    require(root.is_dir(),"Missing project")
    size=0
    files={}
    for folder,dirs,items in os.walk(root,followlinks=False):
        here=Path(folder)
        dirs[:]=sorted(d for d in dirs if not d.startswith(".")and d not in ("venv","node_modules","__pycache__","build","vendor")
                         and not (here/d).is_symlink() and (here/d).resolve().is_relative_to(root))
        for name in sorted(items):
            path=here/name
            if not name.endswith(".py")or path.is_symlink()or not path.resolve().is_relative_to(root):continue
            if not path.is_file()or path.stat().st_size>1000000:continue
            try:content=path.read_text(encoding="utf-8-sig")
            except UnicodeError:continue
            size+=len(content)
            require(size<=50000000,"Project exceeds local study cap")
            files[path.relative_to(root).as_posix()]=content
    require(files,"Missing Python files")
    return files


def describe(p):
    x=p["expr"]
    k=p["op"]
    y=p["want"]
    if k=="raises":return f"expect {y} during {x}"
    if k=="completes":return f"check {x} completes without {y}"
    if k=="implication":return f"require the first condition and test the second in {x}"
    if k=="exclude":return f"reject {y} as the result of {x}"
    if k=="equal":return f"expect {y} from {x}"
    return f"expect {x} to be {y}"


def preview(files,brief):
    r=solve(brief,files)
    plans=decode(base64.b64decode(r["graph"]))
    ix=r["selected"]["combined"]
    out=dict(semantic_digest=r["semantic"],candidates=r["n"],wire_bytes=r["bytes"],wire=r["graph"],issue_digest=r["observed"])
    if ix is not None:
        p=plans[ix]
        record=next(x for x in r["actual"]if x["index"]==ix)
        out.update(status="failure candidate on this revision",claim=describe(p),plan=p,source=r["audit"][ix],evidence=record["base"])
    elif r["conflicts"]:
        c=r["conflicts"][0]
        out.update(status="conflict",question=f"Which outcome is intended for {c['action']}?",alternatives=c["alternatives"])
    elif plans:
        a=max(range(len(plans)),key=lambda i:(r["audit"][i]["weight"],r["audit"][i]["prior"]))
        out.update(status="no confirmed failure",nearest=plans[a],checks=r["audit"],
                   question=f"What outcome should this operation produce on the reported input: {plans[a]['expr']}?")
    else:
        out.update(status="missing contract",question="Which concrete action shows the problem, and what should it produce?")
    return out


if __name__=="__main__":
    warnings.simplefilter("ignore")
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project",type=Path)
    parser.add_argument("issue",type=Path)
    args=parser.parse_args()
    brief=args.issue.read_text(encoding="utf-8-sig")
    require(len(brief)<=16384,"Report exceeds study limit")
    print(json.dumps(preview(load(args.project),brief),indent=2))
