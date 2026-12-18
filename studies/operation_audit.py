"""Independent differential checks on sealed code, plus a no-repair control."""
from .operation_owner import *
from forma.paths import *
from forma import lab


def changed(t):
    # No proposed code or predicted outcome is consulted.
    r=random.Random(int(key(["contrast-1",t["id"]])[:12],16))
    def alter(x):
        if type(x)is int:return r.choice([-33,-12,-7,8,11,15,19,25,32,63,100,x+1,x-1])
        if type(x)is float:return r.uniform(-7,12)
        if type(x)is list:
            v=list(x)
            if v:v.append(r.choice(v))
            r.shuffle(v)
            return v
        if type(x)is str:return "".join(r.choices(x+"aA! 123-.é_",k=r.randrange(1,17)))
        return x
    seen={key(x)for x,y in t["rows"]}
    inputs=[]
    for _ in range(300):
        row=list(r.choice(t["rows"])[0])
        for i in r.sample(range(len(row)),r.randrange(1,len(row)+1)):
            row[i]=alter(row[i])
        if key(row)in seen:continue
        inputs.append(row);seen.add(key(row))
        if len(inputs)==36:break
    return inputs


def audit():
    tasks=read(C)["tasks"]
    lock=read(D/"lock.json")
    scores=read(D/"scores.json")
    cases=[]
    items=[]
    for i,t in enumerate(tasks):
        p=D/f"{i:04}.json"
        require(sha(p)==lock[str(i)],"Different learner")
        result=read(p)["results"]
        calls=changed(t)
        candidates={}
        for arm,code in [("reference",t["raw"]),("unchanged",t["masked"])]+[(k,v.get("code"))for k,v in result.items()]:
            if not code:continue
            if code not in candidates:
                candidates[code]=len(cases)
                cases.append((code,t["name"],calls))
        items.append((candidates[t["raw"]],{arm:candidates.get(c)for arm,c in [
            ("unchanged",t["masked"]),*[(k,v.get("code"))for k,v in result.items()]]}))
    replies,bills=lab.group(cases,size=16)
    out=[]
    totals=Counter()
    for i,(ref,guesses)in enumerate(items):
        truth=replies[ref]
        valid=[j for j,y in enumerate(truth.results)if y["ran"]]
        totals["checked"]+=int(len(valid)>0)
        totals["inputs"]+=len(valid)
        here={}
        for arm,idx in guesses.items():
            status="untested"
            if idx is not None and valid:
                resp=replies[idx].results
                status="pass" if all(j<len(resp)and resp[j]["ran"] and lab.equal(resp[j]["value"],truth.results[j]["value"])for j in valid)else "wrong"
            here[arm]=status
            if arm!="unchanged" and scores[i]["status"][arm]=="pass":
                totals[arm+"_"+status]+=1
                if status=="pass" and here.get("unchanged")=="wrong":totals[arm+"_changed"]+=1
        out.append(dict(id=i,valid=len(valid),arms=here))
    seal(D/"contrast.json",dict(source=sha(__file__),rows=out,totals=totals,receipt=bills))
    print(totals)


if __name__=="__main__":audit()
