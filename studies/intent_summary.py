"""Generate a human-readable, verifiable case register from the archived reproduction experiment."""
from intent_core.trial import *
from html import escape
import math


def register(folder):
    src=OUT/folder
    report=read(src/"scores.json")
    ledger=report["ledger"]
    base=STORE/folder
    parts=["# Reproduction ledger","","Development material."if folder!="holdout"else "Independent issue/revision comparisons.",
           "","A passing transition tests only the listed condition. No project was edited. Crash disappearance is counted separately from a positive output or predicate.","",
           "| Project | Issues | Submitted | Positive checks | Crash checks |",
           "|---|---:|---:|---:|---:|"]
    for repo in sorted(report["projects"]):
        items=[t for t in ledger if t["repo"]==repo]
        passes=[t for t in items if t["arms"][PRIMARY]=="reproduced"]
        weak=sum(t["kind"]=="completes"for t in passes)
        parts.append(f'| {repo} | {len(items)} | {sum("chosen"in t for t in items)} | {len(passes)-weak} | {weak} |')
    parts+=["","## Frozen checks that reproduced",""]
    for row in ledger:
        if row["arms"][PRIMARY]!="reproduced":continue
        f=base/"replay"/("%04d.json"%row["i"])
        require(sha(f)==row["sha"],"Modified replay")
        d=read(f)["tests"][str(row["chosen"])]
        q=d["plan"]
        url="https://github.com/"+row["repo"]
        parts+=["### "+row["repo"]+" #"+str(row["issue"]),"",
                f'[Issue]({url}/issues/{row["issue"]}) · [Base revision]({url}/commit/{row["base"]}) · [Developer revision]({url}/commit/{row["developer"]})',"",
                "The submitted relation was **"+row["kind"]+"**. It came from "+row["strategy"]+".","","~~~python",
                q["setup"],"observation = "+q["expr"],"~~~",""]
        parts+=["~~~text","Expected operand "+repr(q["want"])]
        for label,run in zip(["Before","After"],d["runs"]):
            observed=run[0]["outcome"]
            desc=observed.get("representation",observed.get("error","unknown"))
            parts.append(label+"  "+desc.replace("~~~","~ ~ ~")[:1250])
        parts+=["~~~","","Changed source paths reached during the action include "+", ".join(chr(96)+p+chr(96)for p in d["changed"][0][:4])+".",""]
    parts+=["## All outcomes","","| Issue | Probes | Decision | Category |","|---|---:|---|---|"]
    for v in ledger:
        url="https://github.com/"+v["repo"]+"/issues/"+str(v["issue"])
        parts.append(f'| [{v["repo"]} #{v["issue"]}]({url}) | {v["candidates"]} | {v["arms"][PRIMARY]} | {v.get("kind","")} |')
    atomic(src/"cases.md",("\n".join(parts)+"\n").encode())
    print(folder,len(ledger),"rows",len(parts))


if __name__=="__main__":register(sys.argv[1])
