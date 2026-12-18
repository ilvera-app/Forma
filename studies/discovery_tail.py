"""Post-score stress on every additional supported row. No choice or model changes."""
from .discovery_sources import *
from .discovery_table_grade import table_program,replay
from forma import discover as d
from collections import Counter

def extra():
    pin=read(OUT/"tables.json")
    require(pin["archive"]==sha(path(0)),"Source mismatch")
    known={sid:{x[0]for x,y in rows}for sid,rows in read(LOCAL/"t-shown.json").items()}
    for sid,rows in read(LOCAL/"t-test.json").items():known[sid].update(x[0]for x,y in rows)
    blocked={x[0]for f in ("fit","visible","hidden")for rows in read(LOCAL/(f+".json")).values()for x,y in rows if len(x)==1}
    def valid(t,n):return type(t)is str and len(t)<=n and t.replace("\t"," ").isprintable()
    rows={}
    with zipfile.ZipFile(path(0))as z:
        for f in z.namelist():
            k=key(f)
            if k not in known:continue
            outputs=json.loads(z.read(f))["Rows"]
            inputs=z.read(f.replace("output.json","input.txt")).decode("utf-8-sig").splitlines()
            examples={x:y for x,y in zip(inputs,outputs,strict=True)if x not in blocked and x not in known[k]
                and valid(x,512)and all(valid(v,256)for v in y)}
            rows[k]=[[[x],y]for x,y in examples.items()]
    require(set(rows)==set(known),"Missing source")
    return rows

def assess():
    first=read(LOCAL/"t-initial.json");new=read(LOCAL/"t-revised.json")
    grades={k:v for i in range(4)for k,v in read(LOCAL/f"t-graded-{i}.json").items()}
    tails=extra()
    info={};check={}
    for k,t in grades.items():
        add=tails[k];info[k]=dict(calls=len(add),methods={})
        if add:check[k]=dict(inputs=add[:8],programs=[])
        for tag,g in t["grades"].items():
            chosen=(new[k]if tag=="revised"else first[k][tag])["chosen"]
            initial=bool(g["whole"]and all(g["whole"]))
            passed=[];wrong=set()
            for j,flags in enumerate(g["columns"]):
                if not flags or not all(flags):
                    passed.append(False);continue
                q=chosen[j]
                require(d.source(1,q["parts"])==q["source"],"Wrong renderer")
                first_error=next((ix for ix,(x,y)in enumerate(add)if d.execute(q["parts"],x)!=y[j]),None)
                passed.append(first_error is None)
                if first_error is not None:wrong.add(first_error)
            info[k]["methods"][tag]=dict(initial=initial,whole=initial and all(passed),fields=sum(passed),
                                         changing=sum(good and varying for good,varying in zip(passed,t["varying"])))
            if add and initial:
                candidate=table_program([q["source"]for q in chosen])
                check[k]["programs"].append([candidate,all(passed)])
                for i in sorted(wrong):
                    if add[i]not in check[k]["inputs"]:check[k]["inputs"].append(add[i])
    summary=dict(tables=len(info),with_extra=sum(bool(v)for v in tails.values()),total=sum(map(len,tails.values())))
    for tag in ("basic","trained","expanded","revised"):
        rows=[r["methods"][tag]for r in info.values()]
        summary[tag]=dict(whole=sum(r["whole"]for r in rows),fields=sum(r["fields"]for r in rows),
             changing=sum(r["changing"]for r in rows),challenged=sum(r["methods"][tag]["initial"]and r["calls"]>0 for r in info.values()),
             failed=sum(r["initial"]and not r["whole"]for r in rows))
    print(summary,seal(OUT/"tails.json",dict(script=sha(__file__),summary=summary,
          witnesses=seal(LOCAL/"tail-checks.json",check),details=seal(LOCAL/"tail-results.json",info))))

def verify(part):
    cases=read(LOCAL/"tail-checks.json");proof=[];count=0
    for k in sorted(cases)[part::4]:
        case=cases[k]
        if not case["programs"]:continue
        effects,p=replay(sorted(set(t for t,v in case["programs"])),case["inputs"])
        proof.extend(p)
        for t,ok in case["programs"]:
            flags=[v==lab.literal(y)for v,(x,y)in zip(effects[t],case["inputs"],strict=True)]
            require(all(flags)==ok,"Guest disagrees")
            count+=1
    print(count,seal(OUT/f"tail-proof-{part}.json",dict(n=count,receipts=proof)))
if __name__=="__main__":
    from forma import lab
    if sys.argv[1]=="assess":assess()
    else:verify(int(sys.argv[1]))
