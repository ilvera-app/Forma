"""Lock evidence-constrained decisions before the scorer can access final calls."""
from collections import Counter,defaultdict
from forma import focus_review as review
from forma.paths import *
from .focus_sources import OUT,LOCAL
from .focus_grade import pairs
import sys
TAGS=("simple","focus","within")

def gather(field):
    rows={}
    for i in range(4):
        pin=read(OUT/f"review-{i}.json")
        f=LOCAL/(("verify"if field=="checks"else "final")+f"-{i}.json")
        require(pin["freeze"]==sha(OUT/"review-freeze.json")and sha(f)==pin[field],"Changed observations")
        rows.update(read(f))
    return rows

def select():
    fixed=read(OUT/"review-freeze.json")
    require(sha(review.__file__)==fixed["runtime"]and sha(LOCAL/"review.json")==fixed["answers"],"Changed")
    checks=gather("checks")
    plans={}
    for k,item in read(LOCAL/"review.json").items():
        plan={}
        for tag in TAGS:
            order=item[tag]
            require(sorted(order)==list(range(len(checks[k]))),"Missing alternative")
            j,failures=review.screen(order,checks[k])
            plan[tag]=dict(first=order[0]if order else None,selected=j,failures=failures)
        plans[k]=plan
    print(seal(OUT/"decisions.json",dict(script=sha(__file__),decisions=seal(LOCAL/"decisions.json",plans))))

def assess():
    pin=read(OUT/"decisions.json")
    require(sha(__file__)==pin["script"]and sha(LOCAL/"decisions.json")==pin["decisions"],"Decision changed")
    current=read(LOCAL/"decisions.json")
    checks=gather("checks");final=gather("final")
    require(sha(LOCAL/"verification.json")==read(OUT/"challenge.json")["future"],"Changed task")
    tasks=read(LOCAL/"verification.json");answers=read(LOCAL/"review.json")
    groups=defaultdict(list)
    for k,task in tasks.items():
        check=checks[k];test=final[k]
        require(all(len(r)==len(task["final"])>0 for r in test),"Missing checks")
        def solved(j):
            return j is not None and all(check[j][:2])and all(test[j])
        def clean(j):return solved(j)and all(check[j])
        out=dict(task=k,source=task["source"],offered=bool(test),possible=any(map(clean,range(len(test)))),
                 calls=len(task["check"]),unseen=len(task["final"]))
        for tag,plan in current[k].items():
            first=plan["first"];chosen=plan["selected"]
            refused=first is not None and first!=chosen
            refuted=refused and False in check[first]
            out[tag]=dict(before=solved(first),after=clean(chosen),all_before=clean(first),
                proposed=chosen is not None,blocked=refused,refuted=refuted,unknown=refused and not refuted,
                would_pass_final=refused and solved(first),caught=refuted and not solved(first),
                repaired=refused and clean(chosen),wrong_after=chosen is not None and not clean(chosen),
                high=(answers[k]["confidence"]or 0)>=.75,high_right=(answers[k]["confidence"]or 0)>=.75 and clean(first))
        groups["all"].append(out);groups[task["source"][0]].append(out)
        if task["fresh"]:groups["new"].append(out)
        if len(task["final"])>=2:
            groups["multiple"].append(out)
            if task["fresh"]:groups["new_multi"].append(out)
    report={}
    for label,rows in groups.items():
        d=dict(n=len(rows),**{field:sum(r[field]for r in rows)for field in ("offered","possible","calls","unseen")})
        for tag in TAGS:
            d[tag]={field:sum(r[tag][field]for r in rows)for field in rows[0][tag]}
        def compare(a,u,b,v):
            return pairs([r[a][u]for r in rows],[r[b][v]for r in rows])
        d["changes"]={tag:compare(tag,"after",tag,"before")for tag in TAGS}
        d["against_shortest"]={t:compare("within",t,"simple",t)for t in ("before","after")}
        report[label]=d
    print(seal(OUT/"challenge-scores.json",dict(stats=report,details=seal(OUT/"challenge-tasks.json",groups["all"]))))
    print(report["all"])
if __name__=="__main__":select()if sys.argv[1]=="select"else assess()
