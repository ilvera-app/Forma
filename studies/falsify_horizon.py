"""Extra disjoint differential calls, generated without looking at any prediction."""
from studies.horizon_trials import *
import string,math
from collections import defaultdict

D=STORE/"stress"
P=4


def challenges(t):
    rng=random.Random(int(key(["fresh-stress-horizon",t["id"]])[:16],16))
    seen={key(x)for x,y in t["rows"]}|{key(x)for x in changed(t)}
    result=[]
    def mutate(z):
        if type(z)is int:return rng.choice([rng.randint(-18,60),-9,9,13,16,20,27,64,100,-10,-3,6,8])
        if type(z)is float:return rng.choice([rng.uniform(-13.,31.),-.00001,.00001,0.0,math.pi,1.0,2.0,-2.0,1.5,3.5])
        if type(z)is str:
            alphabet=rng.choice([string.digits,string.ascii_letters+string.digits," \t\n.-/,012#éπ_!a",z+" x0a",string.hexdigits])
            return "".join(rng.choices(alphabet,k=rng.randint(0,27)))
        if type(z)is list:
            v=[mutate(rng.choice(z or [0])) for _ in range(rng.randint(0,10))]
            if v and rng.random()<.25:v+=v[:2]
            return v
        return z
    for _ in range(2600):
        a,b=rng.choices(t["rows"],k=2)
        x=list(a[0])
        for j in rng.sample(range(len(x)),rng.randint(1,len(x))):
            x[j]=b[0][j]if rng.random()<.2 else mutate(x[j])
        tag=key(x)
        if tag in seen:continue
        seen.add(tag)
        result.append(x)
        if len(result)==256:break
    return result


def trials():
    tmp=defaultdict(list)
    for k in ("repair","diagnosis","creation"):
        results=read(RESULT/(k+".json"))["ledger"]
        for i,t in enumerate(population(k)):
            if "raw"not in t:continue
            r=results[i]
            require(t["id"]==r["id"],"Source mismatch")
            tmp[t["id"]].append((t,k,i,r))
    return list(tmp.values())


def pending(j):
    locks={k:read(RESULT/(k+"-lock.json"))for k in ("repair","diagnosis","creation")}
    for i,group in enumerate(trials()):
        if i%P!=j:continue
        file=D/f"{i:04}.json"
        if file.exists():continue
        t=group[0][0]
        inputs=challenges(t)
        if not inputs:
            seal(file,dict(id=t["id"],valid=0,attempt=0,answers={}))
            continue
        tests=[(t["raw"],t["name"],inputs)]
        refs={}
        for src,k,pos,record in group:
            f=STORE/k/f"{pos:04}.json"
            require(sha(f)==locks[k][str(pos)],"Modified solution")
            answers=read(f)["results"]
            for a,x in answers.items():
                if record["arms"][a]["status"]!="pass":continue
                spec=(x["code"],"compute" if a=="solver"else t["name"],inputs)
                if spec not in tests:tests.append(spec)
                refs[k+"/"+a]=tests.index(spec)
        # Re-evaluate the damaged baseline even when it already failed.
        for src,k,pos,record in group:
            if k=="creation":continue
            baseline=(src["masked"if k=="repair"else "damaged"],t["name"],inputs)
            if baseline not in tests:tests.append(baseline)
            refs[k+"/unchanged"]=tests.index(baseline)
        batches,bill=lab.group(tests,size=8)
        valid={j:y["value"]for j,y in enumerate(batches[0].results)if y["ran"]}
        answers={}
        for arm,index in refs.items():
            reply=batches[index].results
            failures=[p for p,y in valid.items()if p>=len(reply)or not reply[p]["ran"]or not lab.equal(reply[p]["value"],y)]
            detail=None
            if failures:
                p=failures[0]
                detail=dict(inputs=inputs[p],wanted=str(valid[p])[:100],got=str(reply[p])[:160]if p<len(reply)else "missing")
            answers[arm]=dict(failed=len(failures),example=detail)
        seal(file,dict(id=t["id"],valid=len(valid),attempt=len(inputs),answers=answers,inputs=key(inputs)))
        if i%40<4:print(i,flush=True)


def grade_stress():
    totals=defaultdict(Counter)
    count=Counter()
    logs={}
    for i,group in enumerate(trials()):
        file=D/f"{i:04}.json"
        d=read(file)
        require(d["id"]==group[0][0]["id"],"Mixed stress cases")
        logs[str(i)]=sha(file)
        count["evaluated"]+=int(d["valid"]>0)
        count["calls"]+=d["valid"]
        count["attempted"]+=d["attempt"]
        for arm,x in d["answers"].items():
            c=totals[arm]
            c["seen"]+=1
            if not d["valid"]:c["untested"]+=1
            elif not x["failed"]:c["survived"]+=1
            else:c["refuted"]+=1
    seal(RESULT/"supplement-stress.json",dict(posthoc=True,source=sha(__file__),totals=totals,counts=count,logs=logs))
    print(count,dict(totals))


if __name__=="__main__":
    ready()
    if sys.argv[1]=="grade":grade_stress()
    else:pending(int(sys.argv[1]))
