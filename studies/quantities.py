"""Estimate an unseen numeric program with fixed evidence and a fixed action budget."""
from __future__ import annotations

from collections import Counter
import itertools,math,random,sys,time
import numpy as np

from forma.concepts import Term,execute,same
from forma.imagine import Situation
from forma.joint import Joint
from forma.paths import require,sha,seal,key,STATE,HOME,read,component_name
from forma.quality import default_models,plan
from forma.targets import guest,Unit
from forma.transfer import Library
from forma.history import version

DATA=STATE/"quantities"
OUT=HOME/"results/quantities"
POLICY=HOME/"studies/QUANTITIES.md"
WORKERS=4
PER=60
MODES=("off","inputs","forward","projection","full")
CAP=420


def conditions():
    rng=random.Random(277173)
    for count in (1,2,3,4):
        for j in range(PER):
            size=max(min(3,count),2+j%3)
            xp=list(range(size))
            rng.shuffle(xp)
            # Names here are grading metadata only.
            family="raw"if j%4<1 else "composed"
            available=[("raw",k,k)for k in xp]
            if family!="raw":
                available.extend(("magnitude",k,k)for k in xp)
                available.extend(("product",i,k)for i,k in itertools.combinations_with_replacement(xp,2))
                available.extend((name,i,k)for i,k in itertools.combinations(xp,2)for name in ("min","max"))
            target=rng.sample(available,min(count if count<4 else 2,len(available)))
            weights=[rng.choice([-1,1])*rng.randint(3,240)for _ in target]
            intercept=rng.randint(-145,154)
            def value(r):
                values=[]
                for name,i,k in target:
                    x,y=r[i],r[k]
                    values.append(dict(raw=x,magnitude=abs(x),product=x*y,min=min(x,y),max=max(x,y))[name])
                answer=intercept+sum(w*v for w,v in zip(weights,values,strict=True))
                if count==4:
                    return answer if r[xp[0]]<=0 else (r[xp[0]]-r[xp[-1]])**3
                return answer
            seen=set()
            samples=[]
            while len(samples)<112:
                radius=9 if len(samples)<16 else 50
                row=tuple(rng.randint(-radius,radius)for _ in xp)
                if row not in seen:
                    seen.add(row);samples.append([row,value(row)])
            ident=key([count,j,target,weights,intercept])
            yield dict(id=ident,rows=samples[:16]),dict(expected=samples[16:],features=target,weights=weights,
                       offset=intercept,group=str(count)if count!=4 else"other",pool=family,input_count=size)


def register(label):
    owner=DATA/label
    questions=[]
    tests={}
    for q,r in conditions():
        questions.append(q);tests[q["id"]]=r
    require(len(questions)==len(tests)==4*PER,"Wrong split")
    random.Random(9762).shuffle(questions)
    seal(owner/"observed.json",questions)
    seal(owner/"sealed.json",tests)
    print(seal(OUT/label/"start.json",spec(label)))


def spec(label):
    return dict(model=version()["local"],script=sha(__file__),contract=sha(POLICY),count=4*PER,
                change=sha(POLICY.with_name("QUANTITY_COST.md")),fitting=sha(DATA/label/"observed.json"),held=sha(DATA/label/"sealed.json"),
                budget=CAP,groups=list(MODES))


def pin(label):
    f=OUT/label/"start.json"
    require(spec(label)==read(f),"Version changed")
    return sha(f)


def predict(label,worker):
    saved=pin(label)
    mind=Joint()
    models=default_models()[0],mind.branch("survive")
    library=Library(name="whole-concepts")
    subjects=read(DATA/label/"observed.json")
    rng=random.Random(82+worker)
    for k in range(worker,len(subjects),WORKERS):
        path=DATA/label/"submission"/f"{k}.json"
        if path.exists():
            require(read(path)["pin"]==saved,"Different prediction")
            continue
        row=subjects[k]
        methods=list(MODES)
        rng.shuffle(methods)
        results={}
        for tag in methods:
            start=time.perf_counter()
            s=Situation(row["rows"])
            recalled,_=library.suggest(mind,s)
            result,_=plan(mind,s,"",None,recalled=recalled,budget=CAP,models=models,
                quantities="full"if tag=="projection"else tag,spread=tag in ("forward","full"))
            elapsed=1000*(time.perf_counter()-start)
            calc=result.rounds[-1].get("calculation",{})if result.rounds else {}
            require(result.evaluated<=CAP,"Cost")
            legal=[]
            for item in result.matches:
                if item.t.uses and item.matches:
                    legal.append(item.t.code)
            results[tag]=dict(programs=legal,steps=result.evaluated,internal=calc,duration=elapsed,
                     source=s.source,reason=result.reason)
        seal(path,dict(id=row["id"],pin=saved,methods=results))
        if k//WORKERS%15==0:print(worker,k,flush=True)
    require(saved==pin(label),"Model changed")


def commit(label):
    stamp=pin(label)
    choices=[]
    for k,row in enumerate(read(DATA/label/"observed.json")):
        path=DATA/label/"submission"/f"{k}.json"
        record=read(path)
        require(record["id"]==row["id"]and record["pin"]==stamp,"Changed input")
        choices.append(sha(path))
    print(seal(OUT/label/"submission.json",dict(pin=stamp,files=choices)))

def grade(label):
    output=OUT/label
    stamp=read(output/"submission.json")
    require(pin(label)==stamp["pin"],"New implementation")
    held=read(DATA/label/"sealed.json")
    rows=read(DATA/label/"observed.json")
    report=[]
    units={}
    answers={}
    totals={m:Counter()for m in MODES}
    costs={m:[]for m in MODES}
    for k,item in enumerate(rows):
        challenge=held[item["id"]]
        path=DATA/label/"submission"/f"{k}.json"
        require(sha(path)==stamp["files"][k],"Proposal changed")
        test=item["rows"]+challenge["expected"]
        expected=[v[1]for v in test]
        names=tuple(f"x{j}"for j in range(challenge["input_count"]))
        summary={}
        for tag,rec in read(path)["methods"].items():
            total=totals[tag]
            group=challenge["group"]
            total["uses"]+=rec["steps"]
            total["total"]+=1
            total["count_"+group]+=1
            total["projections"]+=rec["internal"].get("projections",0)
            total["fitted"]+=rec["internal"].get("fitted",0)
            costs[tag].append(rec["duration"])
            if rec["programs"]:total["proposed"]+=1
            possible=False
            best=None
            for i,program in enumerate(rec["programs"]):
                t=Term.read(program)
                simulated=execute(t,[v[0]for v in test])
                possible=possible or key(simulated)==key(expected)
                if i:continue
                u=Unit("compute",names,t,[v[0]for v in test])
                units[u.receipt()]=u
                best=u.receipt()
                answers[best]=expected
            summary[tag]=dict(unit=best,possible=possible,choice=rec["reason"],correct=False)
            total["any_simulated"]+=possible
        report.append(dict(id=item["id"],group=challenge["group"],pool=challenge["pool"],outcomes=summary))
    ids=list(units);verified={};logs=[]
    for k in range(0,len(ids),12):
        batch=ids[k:k+12]
        replies,receipt=guest().evaluate([units[i]for i in batch])
        require(receipt["state"]=="ran","Missing execution")
        logs.append(receipt)
        for i,y in zip(batch,replies,strict=True):
            verified[i]=key(y)==key(answers[i])
    for q in report:
        for tag,c in q["outcomes"].items():
            total=totals[tag];correct=verified.get(c["unit"],False)
            c["correct"]=correct
            total["passed"]+=correct
            total["correct_"+q["group"]]+=correct
            total["wrong"]+=bool(c["unit"])and not correct
        for tag,c in q["outcomes"].items():
            t=q["outcomes"]["full"]["correct"]
            totals[tag]["wins_against_full"]+=c["correct"]and not t
            totals[tag]["losses_against_full"]+=t and not c["correct"]
    for tag in MODES:
        totals[tag]["median_ms"]=float(np.median(costs[tag]))
        print(tag,dict(totals[tag]),flush=True)
    print(seal(output/"result.json",dict(pin=sha(output/"submission.json"),summary=totals,tests=report,proof=logs)))


if __name__=="__main__":
    op,label=sys.argv[1:3]
    component_name(label)
    if op=="predict":predict(label,int(sys.argv[3]))
    else:{"register":register,"commit":commit,"grade":grade}[op](label)
