"""Independent executable subset of the Python test split. Never used for training or validation."""
from . import horizon_measure as h,horizon_data as data
from .horizon_sources import ROOT,OUT
from forma.horizon_sense import clean_source,body_key
from forma.paths import *
from forma import lab
import sys,random,warnings
from collections import Counter


def collect(j):
    warnings.simplefilter("ignore")
    keep=set(read(data.DATA/"test.manifest")["bodies"])
    seen={r["id"]for group in ("links","projects") for r in read(ROOT/group/"completion.json")["tasks"]}
    tasks=[]
    counts=Counter()
    for r in data.records("test",j,3):
        try:
            f=clean_source(r["func_code_string"])
            if not f or body_key(f) not in keep or f.args.args and f.args.args[0].arg in ("self","cls"):continue
            if r["func_code_string"].lstrip().startswith("@"):continue
            x=h.source(f)
        except h.SAFE:continue
        if not x or x["id"]in seen:continue
        seen.add(x["id"])
        counts["syntax"]+=1
        tasks.append(dict(x,package=r["repository_name"],file=r["func_path_in_repository"],brief=r["func_documentation_string"][:500]))
    valid=[]
    for i in range(0,len(tasks),36):
        subset=tasks[i:i+36]
        calls=[(r["raw"],r["name"],h.values(r["id"],r["d"]))for r in subset]
        replies,stats=lab.group(calls,size=12)
        for t,reply in zip(subset,replies):
            examples={key(x):[x,y["value"]]for x,y in zip(reply.calls,reply.results)if y["ran"]
                and len(canonical(y["value"]))<1200}
            if len(examples)<8 or len({key(y) for x,y in examples.values()})<2:continue
            valid.append(dict(t,rows=list(examples.values())))
    seal(ROOT/"cs"/f"measured{j}.json",dict(candidates=counts,tasks=valid,source=sha(__file__)))
    print(j,len(tasks),len(valid),flush=True)


def combine():
    seen=set()
    tasks=[]
    totals=Counter()
    for j in range(3):
        p=read(ROOT/"cs"/f"measured{j}.json")
        totals.update(p["candidates"])
        require(p["source"]==sha(__file__),"Stale build")
        for t in p["tasks"]:
            if t["id"] not in seen:tasks.append(t)
            seen.add(t["id"])
    random.Random(380198).shuffle(tasks)
    seal(ROOT/"cs"/"completion.json",dict(stats=totals,tasks=tasks,source=sha(__file__)))
    print(len(tasks),totals,len({r["package"]for r in tasks}))


if __name__=="__main__":
    if sys.argv[1]=="merge":combine()
    else:collect(int(sys.argv[1]))
