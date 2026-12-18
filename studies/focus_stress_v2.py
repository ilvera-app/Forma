"""Additional falsification. No new choices, and never run downloaded Python on the host."""
import ast,sys,time,zipfile,warnings
from collections import Counter
from .falsify_sources import LOCAL,OUT,path
from .instruments import unwrap
from forma import lab,apprentice as a
from forma.paths import *
from forma.reason import nearby
TAGS=("simple","focus","within")

def perturb(rows):
    # Positive-only and other observed sign constraints respected for scalar inputs.
    known={key(x)for x,_ in rows}
    choices=[]
    def add(xs):
        h=key(xs)
        if h in known:return
        known.add(h);choices.append(xs)
    for i,(xs,_)in enumerate(rows[:8]):
        for j,x in enumerate(xs):
            others=[z[j]for z,y in rows if type(z[j])is type(x)]
            for v in [*others[:5],*nearby(x)]:
                if type(x)is not type(v):continue
                if type(x)in (int,float):
                    if abs(v)>1000:continue
                    if min(others)>=0 and v<0 or min(others)>0 and v==0:continue
                if isinstance(v,(str,list))and len(v)>64:continue
                add(xs[:j]+[v]+xs[j+1:])
            if type(x)is list and x and all(type(t)is int and abs(t)<100 for t in x):
                add(xs[:j]+[[x[0]+1]+x[1:]]+xs[j+1:])
    return sorted(choices,key=lambda q:key(["unseen",q]))[:16]

def standalone(body,name):
    tree=ast.parse(body)
    defs=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name]
    require(len(defs)==1,"Multiple definitions")
    # Keep semantics of the original function, no decorators, helpers or initialization.
    target=defs[0]
    require(not target.decorator_list,"Decorated")
    imports=[n for n in tree.body if isinstance(n,(ast.ImportFrom,ast.Import))and
             (n.module in lab.LIBRARIES and n.level==0 if isinstance(n,ast.ImportFrom)else
              all(k.name in lab.LIBRARIES for k in n.names))]
    text="from __future__ import annotations\n"+ast.unparse(ast.Module(imports+[target],type_ignores=[]))
    lab.limits(text,name)
    return text

def execute(ts,name,rows):
    args=[[lab.literal(a)for a in x]for x in rows]
    outcomes,receipt=lab.execute(ts,name,args,mode="exact",size=8,exact_types=True)
    records=[]
    for src,res in zip(ts,outcomes,strict=True):
        require(digest(src.encode())==res.source and key(res.calls)==key(args),"Replay mismatch")
        values=[]
        for v in res.results:
            try:values.append(unwrap(v["value"])if v["ran"]else None)
            except (ValueError,TypeError,KeyError,IndexError):values.append(None)
        records.append(values if len(values)==len(rows)else [None]*len(rows))
    return records,receipt

def run(part):
    warnings.simplefilter("ignore")
    start=time.perf_counter();records={}
    require(sha(LOCAL/"decisions.json")==read(OUT/"decisions.json")["decisions"]and
            sha(LOCAL/"review.json")==read(OUT/"review-freeze.json")["answers"],"Unfrozen")
    challenge=read(OUT/"challenge.json")
    repo="TheAlgorithms/Python"
    require(sha(path(repo))==challenge["files"][repo]and sha(LOCAL/"verification.json")==challenge["future"]
        and sha(LOCAL/"challenge.json")==challenge["visible"],"Changed evidence")
    visible=read(LOCAL/"challenge.json");cases=read(LOCAL/"verification.json")
    answers=read(LOCAL/"review.json")
    plans=read(LOCAL/"decisions.json")
    ids=[k for k in sorted(cases) if cases[k]["source"][0]==repo and plans[k]["simple"]["selected"]is not None]
    with zipfile.ZipFile(path(repo))as archive:
        files={f.split("/",1)[1]:f for f in archive.namelist()if "/"in f}
        for j,k in enumerate(ids[part::4]):
            d=cases[k];_,file,name=d["source"]
            rows=visible[k]+d["check"]+d["final"]
            new=perturb(rows)
            out=records[k]=dict(status="no admissible inputs")
            if not new or len(rows)+len(new)>256:continue
            try:ref=standalone(archive.read(files[file]),name)
            except (ValueError,TypeError,SyntaxError,KeyError,UnicodeError):
                out.update(status="unsupported source");continue
            (actual,),proof=execute([ref],name,[x for x,y in rows]+new)
            out.update(reference=proof,status="reference did not reproduce")
            if not all(a.same(y,v)for (_,y),v in zip(rows,actual)):continue
            probes=[(x,y)for x,y in zip(new,actual[len(rows):])if y is not None]
            out.update(status="insufficient probes",count=len(probes))
            if len(probes)<3:continue
            selected={tag:answers[k]["programs"][plans[k][tag]["selected"]]for tag in TAGS}
            programs=sorted(set(selected.values()))
            effects,receipt=execute(programs,"compute",[x for x,y in probes])
            out.update(status="checked",replay=receipt,probes=probes)
            for tag,src in selected.items():
                v=effects[programs.index(src)]
                out[tag]=dict(ok=all(a.same(z,y)for z,(x,y)in zip(v,probes)),
                    unknown=sum(q is None for q in v),contradiction=sum(z is not None and not a.same(z,y)for z,(x,y)in zip(v,probes)))
            if j%5==0:print(part,j,round(time.perf_counter()-start,1),flush=True)
    print(seal(OUT/f"stress-v2-{part}.json",dict(script=sha(__file__),decisions=sha(OUT/"decisions.json"),
         data=seal(LOCAL/f"stress-v2-{part}.json",records))))

def report():
    records={};summary={}
    tasks={r["task"]:r for r in read(OUT/"challenge-tasks.json")}
    for part in range(4):
        pin=read(OUT/f"stress-v2-{part}.json")
        f=LOCAL/f"stress-v2-{part}.json"
        require(pin["script"]==sha(__file__)and pin["data"]==sha(f),"Changed evidence")
        records.update(read(f))
    for label in ("all","no_sorts"):
        group={k:r for k,r in records.items()if label=="all"or not tasks[k]["source"][1].startswith("sorts/")}
        keep={k:r for k,r in group.items()if r["status"]=="checked"}
        result=dict(n=len(group),statuses=Counter(r["status"]for r in group.values()),calls=sum(r["count"]for r in keep.values()))
        for tag in TAGS:
            prior=[r[tag]for k,r in keep.items()if tasks[k][tag]["after"]]
            result[tag]=dict(passed_before=len(prior),also_passed=sum(v["ok"]for v in prior),
                   contradicted=sum(v["contradiction"]>0 for v in prior))
        summary[label]=result
    print(summary,seal(OUT/"stress.json",summary))
if __name__=="__main__":report()if sys.argv[1]=="report"else run(int(sys.argv[1]))
