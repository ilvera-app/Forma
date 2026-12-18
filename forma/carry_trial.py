"""Resume a project-specific reasoning session from the longest compatible evidence prefix."""
import argparse,json
from pathlib import Path
from . import carry,unified
from .intent import providers,test_examples
from .project import Project
from .focus_trial import locate
from .tryout import verify
from .paths import STATE,read,key,sha,require,seal

def resume(root,agent,scope,rows,policy="retain"):
    journal=carry.Journal(root,agent)
    # Index by owner, evidence and runtime. A branch with stale evidence never supplies a candidate.
    def address(n):return root/("index-"+key([scope,policy,journal.stamp,rows[:n]])+".json")
    parent=None;count=0
    for n in range(len(rows),1,-1):
        f=address(n)
        if not f.exists():continue
        pin=read(f)
        require(pin["scope"]==scope and pin["evidence"]==key(rows[:n]),"Index mismatch")
        token=pin["handle"]
        require(len(token)==64 and all(t in "0123456789abcdef"for t in token),"Invalid handle")
        record=root/(token+".json")
        require(sha(record)==token,"State mismatch")
        state=read(record)
        require(state["engine"]==journal.stamp and state["scope"]==scope and state["policy"]==policy
                and state["evidence"]==key(rows[:n])and state["observed"]==n,"Wrong memory")
        parent=token;count=n;break
    if count==len(rows):return parent,state,count
    for n in sorted({v for v in (2,4,8,len(rows))if count<v<=len(rows)}):
        parent,result=journal.advance(scope,rows[:n],parent,policy)
        state=result["state"]
        seal(address(n),dict(scope=scope,evidence=key(rows[:n]),handle=parent))
    return parent,state,count

def run(root,request,protected=(),policy="retain"):
    root=Path(root).resolve()
    project=Project.scan(root);defs=providers(project)
    require(set(protected)<=set(project.files),"Unknown protected path")
    ranking,split=locate(request,[n for n in defs if not n.startswith(("_","test"))])
    name=ranking[0]["symbol"]
    out=dict(status="hold",authority=None,ranking=ranking[:5],revision=project.revision)
    def hold(reason):return dict(out,reason=reason)
    if split or len(defs[name])!=1 or defs[name][0]in protected:return hold("Ambiguous or protected owner")
    rows=[];seen=set()
    for _,x,y,r in test_examples(project,{name},defs):
        if r["owner"]!=defs[name][0]:return hold("Unclear evidence owner")
        if key([x,y])in seen:continue
        seen.add(key([x,y]));rows.append([x,y])
    if not 3<=len(rows)<=128 or not 1<=len(rows[0][0])<=4:return hold("Need three to 128 distinct owned calls")
    carry.Situation(rows)
    scope=key([str(root),name,defs[name][0],request])
    store=STATE/"carry"/"projects"/scope
    require(not store.resolve().is_relative_to(root),"Memory must be outside the project")
    token,state,reused=resume(store,unified.Student(),scope,rows[:-1],policy)
    out.update(checkpoint=token,resumed_observations=reused,learned_calls=len(rows)-1,
        withheld=1,remaining=len(state["live"]),refutations=len(state["refuted"]))
    require(Project.scan(root,project.name,project).revision==project.revision,"Project changed")
    if not state["live"]:return hold("No surviving candidate")
    proposal=carry.u.print_program(carry.c.Term.read(state["live"][0]),len(rows[0][0]))
    check=verify(proposal,rows)
    if not check["ok"]:return hold("An independent check failed or could not run")
    return dict(out,status="research preview",function=proposal,check=check,
                scope="Listed examples only. No project edits or authority to proceed.")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("project");p.add_argument("request")
    p.add_argument("--protect",action="append",default=[]);p.add_argument("--build",action="store_true")
    args=p.parse_args()
    try:print(json.dumps(run(args.project,args.request,args.protect,"build"if args.build else "retain"),indent=2))
    except (ValueError,TypeError,SyntaxError,KeyError,OSError)as exc:raise SystemExit("Stopped · "+str(exc))
