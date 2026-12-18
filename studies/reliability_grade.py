"""Audit example-like prose and replay the extra submissions. No learning."""
from studies.horizon_trials import *
import re,doctest
from collections import defaultdict


def classify(t):
    brief=t["brief"]
    tokens=bool(re.search(r">>>|assert\b|example(?:s)?\b|\x60{3}|(?<!\w)"+re.escape(t["name"])+r"\s*\(",brief,re.I))
    match=set()
    try:
        for record in doctest.DocTestParser().get_examples(brief):
            try:
                expr=ast.parse(record.source,mode="eval").body
                if isinstance(expr,ast.Call)and getattr(expr.func,"id",None)==t["name"]:
                    match.add(key([ast.literal_eval(arg)for arg in expr.args]))
            except (TypeError,ValueError,SyntaxError):continue
    except ValueError:pass
    hidden={key(x)for x,y in t["rows"][len(visible(t)):]}
    return tokens,bool(match&hidden)


def grade():
    ready()
    scored=read(OUT/"reliability.json")
    require(scored["weights"]==sha(WEIGHTS),"Model mismatch")
    stats=defaultdict(Counter)
    details=[]
    for k in ("creation","diagnosis","repair"):
        ledger=read(RESULT/(k+".json"))["ledger"]
        for i,t in enumerate(population(k)):
            if k=="creation"and not t["multi"]:continue
            tok,overlap=classify(t)
            c=stats[k]
            c["seen"]+=1
            c["possible_examples"]+=int(tok)
            c["confirmed_input_overlap"]+=int(overlap)
            if not tok:
                c["clean_"+ledger[i]["arms"]["integrated"if k=="creation"else "trained"]["status"]]+=1
            if k!="creation":continue
            f=STORE/"boundaries"/f"{i:04}.json"
            require(sha(f)==scored["stamps"][str(i)],"Inputs altered")
            rows=read(f)
            extra=changed(t)if "raw"in t else []
            inputs=[x for x,y in t["rows"]]+extra
            for tag,v in rows.items():
                a=stats["boundary_"+tag]
                if v["status"]!="submitted":
                    a[v["status"]]+=1
                    continue
                try:
                    code=v["answer"]["code"]
                    queue=[(code,t["name"],inputs)]
                    if extra:queue.append((t["raw"],t["name"],inputs))
                    replies,_=lab.group(queue,size=2)
                    gold={j:y for j,(_,y)in enumerate(t["rows"])}
                    if extra:gold.update({j:r["value"]for j,r in enumerate(replies[-1].results)if j>=len(t["rows"])and r["ran"]})
                    guess=replies[0].results
                    ok=all(j<len(guess)and guess[j]["ran"] and lab.equal(guess[j]["value"],y) for j,y in gold.items())
                    status="pass"if ok else "wrong"
                except Exception:status="unverified"
                a[status]+=1
                if not tok:a["clean_"+status]+=1
                details.append(dict(i=i,prose_examples=tok,case=tag,outcome=status))
    seal(OUT/"reliability-checks.json",dict(stats=stats,details=details,protocol=sha(__file__),posthoc=True,source=sha(OUT/"reliability.json")))
    print(dict(stats))


if __name__=="__main__":grade()
