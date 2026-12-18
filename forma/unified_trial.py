"""Read-only local use of the mixed learner. Do not execute inspected project code."""
from pathlib import Path
import argparse,json
from . import unified,unified_inquiry as inquiry,unified_boundary as boundary
from .intent import providers,test_examples
from .project import Project
from .focus_trial import locate
from .tryout import verify
from .paths import key,require
from .imagine import Situation

def explore(project,text,protect):
    defs=providers(project)
    candidates=[name for name in defs if not name.startswith(("_","test"))]
    ranks,split=locate(text,candidates)
    out=dict(status="hold",authority=None,ranking=ranks[:5],revision=project.revision)
    def hold(reason):return dict(out,reason=reason)
    if split:return hold("Conflicting intent readings")
    name=ranks[0]["symbol"]
    if len(defs[name])!=1 or defs[name][0]in protect:return hold("Protected or ambiguous owner")
    rows=[];proof=[];seen=set()
    for _,x,y,r in test_examples(project,{name},defs):
        if r["owner"]!=defs[name][0]:return hold("Unclear evidence owner")
        if key([x,y])in seen:continue
        seen.add(key([x,y]));rows.append([x,y]);proof.append(r)
    if not 3<=len(rows)<=128 or not 1<=len(rows[0][0])<=4:return hold("Need 3 to 128 distinct examples of 1 to 4 inputs")
    Situation(rows)
    student=unified.Student()
    calls=[x for x,y in rows[2:-1]]
    plan=inquiry.inquire(student,rows[:2],calls,lambda j:rows[2+j][1])
    out.update(symbol=name,file=defs[name][0],observed=proof[:2],
        requested=[dict(receipt=proof[v["j"]+2],refuted=v["refuted"])for v in plan["log"]],
        verification_only=len(rows)-2-len(plan["log"]),attempts=sum(plan["steps"]))
    answer=plan["answer"]
    if answer is None:return hold("No supported program")
    checked=verify(answer["text"],rows)
    out["replay"]=checked
    if not checked["ok"]:return hold("Counterexample or unavailable check")
    out.update(translation=boundary.translation(answer,rows),function=answer["text"],
               structure=answer["term"],status="research preview",scope="Matches the listed calls. No authority to patch.")
    return out

def run(root,request,protected=()):
    root=Path(root)
    project=Project.scan(root)
    require(set(protected)<=set(project.files),"Unknown protected file")
    result=explore(project,request,protected)
    require(project.revision==Project.scan(root,project.name,project).revision,"Project changed")
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project");parser.add_argument("request")
    parser.add_argument("--protect",action="append",default=[])
    args=parser.parse_args()
    print(json.dumps(run(args.project,args.request,args.protect),indent=2))
if __name__=="__main__":
    try:main()
    except (ValueError,TypeError,SyntaxError,KeyError,OSError)as exc:raise SystemExit("Stopped · "+str(exc))
