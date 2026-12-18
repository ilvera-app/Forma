"""Strengthened check with independent implementations and a common untouched tail."""
from .common_guest import *
from .common_grade import summary
from .focus_grade import pairs
from collections import defaultdict
def items():
    return {k:v for i in range(4)for k,v in read(LOCAL/f"strong-{i}.json").items()}

def grade(part):
    warnings.simplefilter("ignore");extra=items()
    source=read(OUT/"intervention.json")
    require(source["answers"]==sha(LOCAL/"intervention.json")and source["runtime"]==sha(HOME/"studies/common_predict.py"),"Changed policy")
    baseline=primary("primary");revision=read(LOCAL/"intervention.json")
    require(set(revision)==set(extra),"Missing evidence")
    obs=read(LOCAL/"visible.json");held=read(LOCAL/"held.json")
    tasks=[];tags={};cases={}
    for i in sorted(extra)[part::4]:
        public=obs[i]+held[i]["rest"]
        rows=public+extra[i]["help"]+extra[i]["unseen"]
        require(len({key(x)for x,y in rows})==len(rows),"Input repeated")
        cases[i]=rows
        tags[i]={(tag,m):z[i][m]["text"]if z[i][m]else None for tag,z in (("initial",baseline),("assisted",revision))for m in MODES}
        for p in sorted(set(src for src in tags[i].values()if src)):
            try:lab.limits(p,"compute")
            except (ValueError,SyntaxError,RecursionError):continue
            tasks.append((i,p,rows))
    table,proof=measure(tasks)
    rows={i:{tag:{m:table.get((i,src),[])for (arm,m),src in methods.items()if arm==tag}for tag in ("initial","assisted")}for i,methods in tags.items()}
    print(len(tasks),seal(OUT/f"intervention-{part}.json",dict(script=sha(__file__),source=sha(OUT/"intervention.json"),
               runs=proof,flags=seal(LOCAL/f"intervention-check-{part}.json",rows))))

def report():
    flags={}
    for part in range(4):
        pin=read(OUT/f"intervention-{part}.json");f=LOCAL/f"intervention-check-{part}.json"
        require(pin["flags"]==sha(f)and pin["script"]==sha(__file__),"Changed checks")
        flags.update(read(f))
    data=items()
    require(set(flags)==set(data),"Lost outcomes")
    obs=read(LOCAL/"visible.json");held=read(LOCAL/"held.json")
    plans={"initial":primary("primary"),"assisted":read(LOCAL/"intervention.json")}
    report={};outcomes={}
    for tag in plans:
        report[tag]={}
        for method in MODES:
            metrics=Counter();passed=[]
            for i,r in flags.items():
                details=plans[tag][i][method]
                n=len(obs[i])+len(held[i]["rest"]);h=len(data[i]["help"])
                f=r[tag][method]
                ok=bool(f and all(f))
                metrics["n"]+=1;metrics["proposed"]+=bool(details)
                metrics["published"]+=bool(f and all(f[:n]))
                metrics["final"]+=bool(f and all(f[:n]+f[n+h:]))
                metrics["complete"]+=ok;metrics["wrong"]+=bool(details)and not ok
                metrics["nontext"]+=all(type(v)is not str for x,y in obs[i]for v in [*x,y])
                passed.append(ok)
                if ok and method!="old":
                    names=set(details["names"])
                    metrics["novel"]+=not details["in_archive"]
                    metrics["composed"]+=details["new_composition"]
                    metrics["loop"]+=bool(names&u.BINDS);metrics["branch"]+="choose"in names
                    metrics["math"]+=bool(names&set("combine difference product power ratio remainder quotient".split()))
            outcomes[tag,method]=passed;report[tag][method]=metrics
        report[tag]["vs_base"]=pairs(outcomes[tag,"student"],outcomes[tag,"base"])
    print(report)
    print(seal(OUT/"strengthened.json",dict(script=sha(__file__),groups=report,
        extra=sum(len(r["help"])for r in data.values()),unseen=sum(len(r["unseen"])for r in data.values()),
        change=pairs(outcomes["assisted","student"],outcomes["initial","student"]))))
if __name__=="__main__":
    from forma import unified_search as u
    report()if sys.argv[1]=="report"else grade(int(sys.argv[1]))
