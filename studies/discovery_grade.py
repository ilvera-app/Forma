"""Report all attempts, including failed programs and cases with no prediction."""
from collections import Counter,defaultdict
from .discovery_sources import *
from .focus_grade import pairs
MODES=("old","base120","learn120","base420","learn420","base1200","learn1200","single")

def aggregate(rows):
    results=dict(n=len(rows))
    results["passed"]={tag:sum(r["passed"][tag]for r in rows)for tag in MODES}
    results["offered"]={tag:sum(r["offered"][tag]for r in rows)for tag in MODES}
    for size in (120,420,1200):
        results[str(size)]=pairs([r["passed"]["learn"+str(size)]for r in rows],[r["passed"]["base"+str(size)]for r in rows])
    hits=[r for r in rows if r["passed"]["learn1200"]]
    results.update(macros=sum(bool(r["macros"])for r in hits),combined=sum(r["fragments"]>=2 for r in hits),
        multi_macro=sum(len(r["macros"])>=2 for r in hits),macro_combo=sum(r["fragments"]>=2 and bool(r["macros"])for r in hits),
        distinct=len({h for r in hits for h in r["macros"]}),literal=sum(r["fragments"]==0 for r in hits))
    return results

def run():
    pin=read(OUT/"freeze.json");data=read(OUT/"split.json")
    require(pin["choices"]==sha(LOCAL/"answers.json")and pin["split"]==sha(OUT/"split.json"),"Changed choices")
    checks={};counts=Counter()
    for part in range(4):
        manifest=read(OUT/f"guest-{part}.json");f=LOCAL/f"grades-{part}.json"
        require(sha(f)==manifest["checks"]and sha(OUT/"freeze.json")==manifest["freeze"],"Changed proof")
        checks.update(read(f))
        for run in manifest["receipts"]:
            counts.update({k:run[k]for k in ("versions","unknown","observed")})
    plans=read(LOCAL/"answers.json")
    test=read(LOCAL/"hidden.json");shown=read(LOCAL/"visible.json");labels=read(LOCAL/"labels.json")
    questions=read(LOCAL/"queries.json")
    require(set(plans)==set(checks)==set(test),"Missing task")
    extra={k:read(LOCAL/f"changed-{k}.json")for k in ("active","fixed")}
    groups=defaultdict(list);costs=defaultdict(Counter)
    for i,programs in checks.items():
        plan=plans[i];n=len(test[i])
        for method,work in plan["work"].items():costs[method].update(work)
        def right(tag,drop=0):
            flags=programs[tag]
            return len(flags)==2+n and all(flags[:2])and all(flags[2+drop:])
        info=next(iter(plan["initial"]["ranked"]),{})
        r=dict(id=i,category=labels[i],passed={tag:right(tag)for tag in MODES},
               offered={tag:bool(plan["programs"][tag])for tag in MODES},n=n,macros=info.get("macros",[]),
               fragments=info.get("fragments",0),status=plan["initial"]["status"])
        if i in questions:
            q=len(questions[i]);require(q<n,"Missing untouched input")
            r["assisted"]={tag:dict(full=right(tag),final=right(tag,q),offered=bool(programs[tag]),
                 mode=extra[tag][i]["mode"]if tag in extra else "initial",
                 extra_work=extra[tag][i]["added"]if tag in extra else 0)for tag in ("learn1200","fixed","active")}
            groups["assisted"].append(r)
        groups["all"].append(r);groups["family/"+labels[i]].append(r)
        if n>=2:groups["multiple"].append(r)
        if n>=8:groups["eight"].append(r)
        if len(set(y for x,y in test[i]+shown[i]))>1:groups["varying"].append(r)
        if shown[i][0][1]!=shown[i][1][1]:groups["visible_change"].append(r)
        if len(shown[i][0][0])>1:groups["multi_input"].append(r)
    assisted={}
    for tag in ("learn1200","fixed","active"):
        part=[r["assisted"][tag]for r in groups["assisted"]]
        assisted[tag]={k:sum(r[k]for r in part)for k in ("full","final","offered","extra_work")}
        assisted[tag].update(n=len(part),modes=Counter(r["mode"]for r in part),pairs=pairs([v["final"]for v in part],
           [r["assisted"]["learn1200"]["final"]for r in groups["assisted"]]))
    summary={g:aggregate(rows)for g,rows in groups.items()}
    for tag in ("no program","unverified","disagreement"):
        selected=[r for r in groups["all"]if r["status"]==tag]
        print(tag,len(selected),sum(t["passed"]["learn1200"]for t in selected))
    print(summary["all"]);print(assisted)
    print(seal(OUT/"scores.json",dict(script=sha(__file__),groups=summary,assisted=assisted,
        costs=costs,counts=counts,hidden_calls=sum(map(len,test.values())),ledger=seal(OUT/"ledger.json",groups["all"]))))
if __name__=="__main__":run()
