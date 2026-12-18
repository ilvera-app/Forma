"""Report every registered comparison, including holds, misses and same-coverage controls."""
from collections import Counter,defaultdict
import math
from forma.paths import *
from .focus_sources import OUT,LOCAL
from .cross_descriptions import strings,snake

def pairs(a,b):
    wins=sum(x and not y for x,y in zip(a,b,strict=True))
    losses=sum(y and not x for x,y in zip(a,b))
    n=wins+losses
    return dict(wins=wins,losses=losses,paired_p=min(1.,2*sum(math.comb(n,k)for k in range(min(wins,losses)+1))/2**n))

def intent():
    pin=read(OUT/"intent-freeze.json")
    require(pin["answers"]==sha(LOCAL/"readings.json")and pin["data"]==sha(OUT/"data.json")
        and read(OUT/"data.json")["roles"]==sha(LOCAL/"roles.json"),"Changed intent")
    roles=read(LOCAL/"roles.json");answers=read(LOCAL/"readings.json")
    groups=defaultdict(list)
    for project,rows in roles.items():
        for j,(name,desc,new)in enumerate(rows):
            _,brief,full=strings(snake(name),desc)
            card={}
            for tag,z in answers[project].items():
                a,b=z[j*2:j*2+2]
                card[tag]=dict(short=a[0]==j,full=b[0]==j,five=j in b,both=a[0]==b[0]==j,
                    same=a[0]==b[0],lost=a[0]==j and b[0]!=j)
            groups["all"].append(card);groups[project].append(card)
            if new:groups["new"].append(card)
            if full!=brief:groups["changed"].append(card)
            if new and full!=brief:groups["changed_new"].append(card)
    result={}
    for g,cases in groups.items():
        def hits(tag,k):return [r[tag][k]for r in cases]
        report={tag:{k:sum(hits(tag,k))for k in cases[0][tag]}for tag in cases[0]}
        result[g]=dict(n=len(cases),**report,pairs={k:pairs(hits("focus",k),hits("old",k))for k in ("both","full")})
    return result

def subset(rows):
    report=dict(n=len(rows))
    tags=list(rows[0]["ok"])
    def hits(tag):return [r["ok"][tag]for r in rows]
    report["solved"]={tag:sum(hits(tag))for tag in tags}
    report["pairs"]={tag:pairs(hits("focus"),hits(tag))for tag in ("old","simple","plain","first")}
    for mode in ("old","plain","focus"):
        report[mode]={k:sum(r[mode][k]for r in rows)for k in ("offered","possible","used","probes","query_cost")}
        if mode=="plain":continue
        proposed=[r for r in rows if r[mode]["offered"]]
        high=[r for r in proposed if r[mode]["accept"]]
        def good(part):return sum(r["ok"][mode] for r in part)
        def mean(v):return sum(v)/len(v)if v else None
        def p(r):return r[mode]["confidence"]
        def band(part):
            return dict(n=len(part),right=good(part),average=mean([p(r)for r in part]))
        pos=[r for r in proposed if r["ok"][mode]]
        neg=[r for r in proposed if not r["ok"][mode]]
        report[mode].update(accepted=band(high),low=band([r for r in proposed if not r[mode]["accept"]]),
            brier=mean([(p(r)-r["ok"][mode])**2 for r in proposed]),
            auc=mean([float(p(i)>p(j))+.5*(p(i)==p(j))for i in pos for j in neg]),
            bins=[band([r for r in proposed if a<=p(r)<b])for a,b in [(0,.25),(.25,.5),(.5,.75),(.75,1.01)]])
    common=[r for r in rows if r["old"]["offered"]and r["focus"]["offered"]]
    report["common"]=len(common)
    for k in (sum(r["focus"]["accept"]for r in common),len(common)//2):
        report[f"keep_{k}"]={tag:sum(r["ok"][tag]for r in sorted(common,key=lambda r:
            (-r[tag]["confidence"]if tag in ("focus","old")else r["length"],r["id"]))[:k])
            for tag in ("focus","old","first")}
    assisted=[r for r in rows if r["assisted"]]
    report["assisted"]=dict(n=len(assisted),**{tag:sum(r["assisted"][tag]for r in assisted)
        for tag in ("none","initial","disagree","asked","changed")})
    return report

def code():
    records={};ledger=Counter()
    for i in range(4):
        p=read(OUT/f"guest-{i}.json");f=LOCAL/f"checks-{i}.json"
        require(sha(f)==p["results"]and p["freeze"]==sha(OUT/"coding-freeze.json"),"Changed replay")
        records.update(read(f))
        for r in p["runs"]:
            for k in ("versions","observed","unknown"):ledger[k]+=r[k]
    data=read(OUT/"data.json")
    require(data["later"]==sha(LOCAL/"later.json")and read(OUT/"coding-freeze.json")["submissions"]==sha(LOCAL/"code.json"),"Changed trials")
    tests=read(LOCAL/"later.json");sub=read(LOCAL/"code.json")
    qs=read(LOCAL/"questions.json")
    require(set(records)==set(tests)and sha(LOCAL/"questions.json")==read(OUT/"questions.json")["inputs"],"Missing evidence")
    groups=defaultdict(list)
    details=[]
    for i,trial in tests.items():
        checks=records[i]
        row=dict(id=i,name=trial["name"],repo=trial["repo"],ok={},assisted={})
        for mode,alternative in [("old","simple"),("plain",None),("focus","first")]:
            r=sub[mode][i]
            choices=r["programs"]
            ranked=[choices[j]for j in r["order"]]
            row[mode]={k:r[k]for k in ("used","probes","query_cost","accept","confidence")}
            row[mode].update(offered=bool(choices),possible=any(all(checks[t])for t in choices))
            row["ok"][mode]=bool(ranked and all(checks[ranked[0]]))
            if alternative:row["ok"][alternative]=bool(choices and all(checks[choices[0]]))
        row["length"]=len(choices[0])if choices else None
        if i in qs:
            n=len(qs[i])
            require(qs[i]==[x for x,_ in trial["later"][:n]]and n<len(trial["later"]),"Wrong extra calls")
            def answer(j):
                return next((t for t in ranked if all(checks[t][:2])and (j is None or checks[t][2+j])),None)
            def passed(t):return t is not None and all(checks[t][:2]+checks[t][2+n:])
            start=ranked[0]if ranked else None
            asked=answer(r["question"])
            row["assisted"]=dict(none=passed(start),initial=passed(answer(0)),disagree=passed(asked),
                                 asked=r["question"]is not None,changed=start!=asked)
        groups["all"].append(row);groups[trial["repo"]].append(row)
        if trial["new"]:groups["new"].append(row)
        if len(trial["later"])>=2:groups["multiple"].append(row)
        if len(trial["later"])>=2 and trial["new"]:groups["new_multi"].append(row)
        details.append(row)
    return dict(groups={k:subset(v)for k,v in groups.items()},receipts=ledger,details=seal(OUT/"tasks.json",details))

if __name__=="__main__":
    result=dict(intent=intent(),code=code(),scorer=sha(__file__))
    print(seal(OUT/"scores.json",result))
    print(result["code"]["groups"]["all"])
    print(result["intent"]["all"])
