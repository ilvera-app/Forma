"""Post-selection ablation of visible evidence and documentation on the actual coding tasks."""
from studies.horizon_trials import *
from studies.horizon_compare import paired

A=STORE/"ablation"
K=("repair","diagnosis","creation")
TAGS=["short","no_doc"]
PARTS=4


def arm(k):return "integrated"if k=="creation"else "trained"


def applicable(k):
    return [(i,t)for i,t in enumerate(population(k))if k!="creation"or t["multi"]]


def send(t,k,tag):
    public=visible(t)
    prompt=job(t,k)
    if tag=="short":
        public=public[:2 if k=="creation"else 3]
    if tag=="no_doc":
        prompt["brief"]=("Implement "+t["name"]+".") if k=="creation"else ""
    return dict(job=prompt,arm=arm(k),visible=public)


def experiment(j):
    before=read(RESULT/"ablation-plan.json")
    require(before["source"]==sha(__file__)and before["weights"]==sha(WEIGHTS),"Protocol drift")
    for k in K:
        with subprocess.Popen([sys.executable,"-B","-u","-m","studies.horizon_worker"],
                              stdin=subprocess.PIPE,stdout=subprocess.PIPE)as p:
            p.stdin.write(canonical(dict(kind=k,index=read(PRIOR)["index"] if k!="creation"else None))+b"\n")
            p.stdin.flush()
            for i,t in applicable(k)[j::PARTS]:
                f=A/k/f"{i:04}.json"
                if f.exists():continue
                results={}
                for tag in TAGS:
                    packet=send(t,k,tag)
                    require(all(x in visible(t)for x in packet["visible"]),"New evidence")
                    if packet==send(t,k,"base"):continue
                    p.stdin.write(canonical(packet)+b"\n")
                    p.stdin.flush()
                    reply=json.loads(p.stdout.readline())
                    if reply.get("code"):require(reply["observed"]==key(packet["visible"]),"Changed examples")
                    results[tag]=dict(reply=reply,receipt=key(packet))
                seal(f,results)
            p.stdin.close()
        require(p.returncode==0,"Worker error")
        print(j,k,flush=True)


def grade_arms():
    hashes={k:{str(i):sha(A/k/f"{i:04}.json")for i,t in applicable(k)}for k in K}
    seal(RESULT/"ablation-lock.json",hashes)
    final={}
    for k in K:
        cases=applicable(k)
        responses=read(RESULT/(k+".json"))["ledger"]
        rows=[]
        for start in range(0,len(cases),36):
            contexts=[]
            queue=[]
            for i,t in cases[start:start+36]:
                f=A/k/f"{i:04}.json"
                require(sha(f)==hashes[k][str(i)],"Changed response")
                guesses=read(f)
                extra=changed(t)if "raw"in t else []
                inputs=[x for x,y in t["rows"]]+extra
                expected=[y for x,y in t["rows"]]
                if extra:
                    ref=len(queue)
                    queue.append((t["raw"],t["name"],inputs))
                else:ref=None
                idx={}
                for tag,g in guesses.items():
                    require(g["receipt"]==key(send(t,k,tag)),"Input mismatch")
                    code=g["reply"].get("code")
                    if code:
                        try:lab.limits(code,t["name"])
                        except Exception:continue
                        idx[tag]=len(queue)
                        queue.append((code,t["name"],inputs))
                contexts.append((i,t,expected,ref,guesses,idx))
            replies=lab.group(queue,size=12)[0]if queue else []
            for i,t,expected,ref,guesses,idx in contexts:
                gold=dict(enumerate(expected))
                if ref is not None:gold.update({j:r["value"]for j,r in enumerate(replies[ref].results)if j>=len(expected)and r["ran"]})
                row=dict(index=i,package=t["package"],base=responses[i]["arms"][arm(k)]["status"])
                for tag,g in guesses.items():
                    answer=g["reply"]
                    status="error"if "error"in answer or answer.get("code")else "hold"
                    if tag in idx:
                        resp=replies[idx[tag]].results
                        status="pass"if all(j<len(resp)and resp[j]["ran"] and lab.equal(resp[j]["value"],y)for j,y in gold.items())else "wrong"
                        if k=="creation":
                            lines=[s[1:]for s in answer["patch"].splitlines()if s.startswith("+")and not s.startswith("+++")]
                            if "\n".join(lines).strip()!=answer["code"].strip():status="patch_error"
                    row[tag]=status
                rows.append(row)
        summary={}
        for tag in TAGS:
            relevant=[r for r in rows if tag in r]
            summary[tag]=dict(base=Counter(r["base"]for r in relevant),reduced=Counter(r[tag]for r in relevant),
                              paired=paired([(r["package"],r["base"]=="pass",r[tag]=="pass")for r in relevant]))
        final[k]=dict(summary=summary,rows=rows)
        print(k,summary,flush=True)
    seal(RESULT/"supplement-ablation.json",final)


if __name__=="__main__":
    ready()
    cmd=sys.argv[1]
    if cmd=="plan":
        seal(RESULT/"ablation-plan.json",dict(source=sha(__file__),weights=sha(WEIGHTS),posthoc=True,
             question="Does reducing visible examples or removing prose change passes and wrong submissions?",
             grade="Score all original public and hidden examples and extra contrasts. Report changed input pairs only.",
             selection=sha(RESULT/"lock.json")))
    elif cmd=="grade":grade_arms()
    else:experiment(int(cmd))
