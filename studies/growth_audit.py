"""Independent product certificates and partition-based equivalence audit of all three cohorts."""
from collections import Counter
from . import growth_owner as first,expand_owner as second,revise_owner as third
from . import growth_teacher as teacher
from forma.paths import *
from forma import growing_language as g


def quotient(t,b,v):
    require(v[0]==0 and set(v)==set(range(len(b))) and len(v)==len(t) and
        all(v[row[j]]==b[v[i]][j] for i,row in enumerate(t)for j in range(4)),"Lost factor")


def proof(p,tables):
    if p.get("base"):return tables[p["id"]],0
    x,left=proof(p["left"],tables)
    y,right=proof(p["right"],tables)
    a,b=p["projections"]
    index={pair:i for i,pair in enumerate(zip(a,b,strict=True))}
    require(len(index)==len(a) and index[0,0]==0,"Not a reachable product")
    t=[[index[x[i][j],y[k][j]] for j in range(4)]for i,k in zip(a,b)]
    quotient(t,x,a)
    quotient(t,y,b)
    require(key(t)==p["id"],"Incorrect program id")
    return t,1+max(left,right)


def equivalent(m,p):
    if not p:return "held"
    split=len(m['delta'])
    table=m["delta"]+[[v+split for v in row]for row in p["delta"]]
    colors=m["output"]+p["output"]
    while colors[0]==colors[split]:
        seen={}
        nxt=[seen.setdefault((colors[i],*(colors[q]for q in row)),len(seen))for i,row in enumerate(table)]
        if len(set(colors))==len(seen):return "exact"
        colors=nxt
    return "wrong"


def convert(task):
    return second.machine([(n,w,False)for n,w in task[0]],task[1])


def audit():
    root=first.OUT
    library=read(root/"language.json")
    tables={key(t):t for t in library["tables"]}
    for p,c,v in library["links"]:quotient(tables[p],tables[c],v)
    for x in library["archive"]:
        if x:
            g.validate(x,{})
            t=x["code"]["delta"]
            tables[key(t)]=t
    for task,p in zip(teacher.curriculum(),library["roots"],strict=True):
        require(equivalent(convert(task),p)=="exact","Wrong root")
    records=read(root/"scores.json")
    lock=read(root/"before.json")
    require(lock["sources"]==first.sources() and lock['training']==key(teacher.training()) and
            lock["learner"]==key(library),"Different training data")
    seen={first.signature(x)for x in teacher.curriculum()}
    outcomes=Counter()
    checks=0
    examples=[]
    for i,r in enumerate(lock["tasks"]):
        require(r["signature"]==first.signature(r["task"]) and r["signature"] not in seen,"Duplicate task")
        seen.add(r["signature"])
        path=root/f"predictions/{i:02}.json"
        require(sha(path)==read(root/"lock.json")[str(i)],"Corrupt packet")
        for arm,v in read(path)["rows"].items():
            status=equivalent(convert(r["task"]),v["code"])
            require(status==records[i]["rows"][arm]["status"],"Wrong grade")
            checks+=1
            if arm=="recursive" and v["code"]:
                t,depth=proof(v["proof"],tables)
                require(t==v["code"]["delta"],"Formula differs")
                outcomes[str(depth)]+=1
                if depth==2:examples.append(i)
    for o in (second,third):
        d=read(o.OUT/"before.json")
        require(o.sources()==d['sources'],"Different transfer experiment")
        log=read(o.OUT/"scores.json")
        for i,sess in enumerate(d["suite"]):
            file=o.OUT/f"batch{i}.json"
            require(sha(file)==read(o.OUT/"lock.json")[str(i)],"Changed batch")
            data=read(file)
            for j,t in enumerate(sess["trials"]):
                require(t["signature"] not in seen,"Reused task")
                seen.add(t["signature"])
                for arm,v in data["trials"][j].items():
                    status=equivalent(t["machine"],v["code"])
                    require(status==log[i*12+j]["rows"][arm]["status"] and len(v["queries"])<=12,
                            "Incorrect observation count or grade")
                    if v["code"] and v["route"]=="repair":
                        b=v["proof"]
                        for k,name in enumerate(("left","right")):
                            quotient(v["code"]["delta"],b[name],b["projections"][k])
                    checks+=1
    result=dict(checks=checks,distinct=len(seen),depths=outcomes,nested=examples,
                hashes=[sha(o.OUT/"scores.json")for o in (first,second,third)],audit=sha(__file__))
    seal(root/"audit.json",result)
    print(result)


if __name__=="__main__":audit()
