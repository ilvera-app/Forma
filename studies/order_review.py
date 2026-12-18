"""Post-selection consistency. Reverse public observations, leaving wording and hidden evidence unchanged."""
from studies.evidence_control import applicable,arm
from studies.horizon_trials import *
import collections

O=STORE/"reversal"


def packet(k,t):
    return dict(job=job(t,k),visible=visible(t)[::-1],arm=arm(k))


def test(j):
    for k in ("creation","diagnosis"):
        with subprocess.Popen([sys.executable,"-B","-u","-m","studies.horizon_worker"],
             stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
            p.stdin.write(canonical(dict(kind=k,index=read(PRIOR)["index"]if k=="diagnosis"else None))+b"\n")
            p.stdin.flush()
            for i,t in applicable(k)[j::4]:
                f=O/k/f"{i:04}.json"
                if f.exists():continue
                q=packet(k,t)
                p.stdin.write(canonical(q)+b"\n")
                p.stdin.flush()
                r=json.loads(p.stdout.readline())
                if r.get("code"):require(r["observed"]==key(q["visible"]),"Different input")
                seal(f,dict(reply=r,receipt=key(q)))
            p.stdin.close()
        require(p.returncode==0,"Worker error")
        print(j,k,flush=True)


def grade_order():
    all_stats={}
    log={k:{str(i):sha(O/k/f"{i:04}.json")for i,t in applicable(k)}for k in ("creation","diagnosis")}
    seal(OUT/"order-lock.json",dict(source=sha(__file__),posthoc=True,weights=sha(WEIGHTS),log=log))
    for k in log:
        q=[]
        items=[]
        report=read(RESULT/(k+".json"))["ledger"]
        for i,t in applicable(k):
            a=arm(k)
            original=read(STORE/k/f"{i:04}.json")["results"][a]
            f=O/k/f"{i:04}.json"
            doc=read(f)
            require(doc["receipt"]==key(packet(k,t)) and sha(f)==log[k][str(i)],"Mismatch")
            prediction=doc["reply"]
            code=prediction.get("code")
            record=dict(i=i,changed=code!=original.get("code"),prior=report[i]["arms"][a]["status"])
            items.append(record)
            if code is None:
                record["new"]="error"if "error"in prediction else "hold"
                continue
            if k=="creation":
                lines=[s[1:]for s in prediction["patch"].splitlines()if s.startswith("+")and not s.startswith("+++")]
                require("\n".join(lines).strip()==code.strip(),"Unmatched preview")
            extra=changed(t)if "raw"in t else []
            inputs=[x for x,y in t["rows"]]+extra
            record["label"]=[y for x,y in t["rows"]]
            record["idx"]=len(q)
            q.append((code,t["name"],inputs))
            if extra:
                record["ref"]=len(q)
                q.append((t["raw"],t["name"],inputs))
        batches,_=lab.group(q,size=12)
        counts=Counter()
        for row in items:
            if "idx"in row:
                gold=dict(enumerate(row.pop("label")))
                start=len(gold)
                if "ref"in row:gold.update({j:r["value"]for j,r in enumerate(batches[row.pop("ref")].results)if j>=start and r["ran"]})
                resp=batches[row.pop("idx")].results
                row["new"]="pass"if all(j<len(resp)and resp[j]["ran"] and lab.equal(resp[j]["value"],v)for j,v in gold.items())else "wrong"
            counts["code_changed"]+=int(row["changed"])
            counts["verdict_changed"]+=int(row["prior"]!=row["new"])
            counts[row["prior"]+"_"+row["new"]]+=1
            counts["new_"+row["new"]]+=1
        all_stats[k]=dict(counts=counts,ledger=items)
        print(k,counts)
    seal(OUT/"order.json",dict(arms=all_stats,source=sha(__file__),log=sha(OUT/"order-lock.json")))


if __name__=="__main__":
    ready()
    if sys.argv[1]=="grade":grade_order()
    else:test(int(sys.argv[1]))
