"""Anonymous numerical retest plus new tasks and deliberately concealed changes."""
from __future__ import annotations

from collections import Counter
import itertools,math,random,sys,time

from forma.concepts import Term,execute,same
from forma.imagine import Situation
from forma.joint import Joint
from forma.paths import require,sha,seal,key,STATE,HOME,read,component_name
from forma.quantities import available
from forma.quality import default_models,plan
from forma.targets import guest,Unit
from forma.transfer import Library
from forma.history import version
from .separate_instruments import roster,DATA as EARLIER

DATA=STATE/"quantities/mixed"
OUT=HOME/"results/quantities/mixed"
POLICY=HOME/"studies/QUANTITY_TRANSFER.md"
WORKERS=4
MODES=("initial","wide","off","inputs","forward","full")
CAP=420


def mixed():
    rng=random.Random(92103)
    for family in ("strings","collections","mixed","delayed"):
        for j in range(30):
            a,b,c=[rng.choice((-1,1))*rng.randint(251,3072)for _ in range(3)]
            examples=[]
            while len(examples)<37:
                length=rng.randint(1,8)if len(examples)<13 else rng.randint(15,35)
                z=rng.randint(-12,10)
                t=rng.choice("ruoyi")
                s="".join(rng.choices("ruoyi",k=length))
                v=[rng.randint(-5,5)for _ in range(length)]
                w=[rng.randint(-7,1)for _ in range(rng.randint(2,7))]
                u=rng.choice((t,"q"))
                if family=="strings":
                    args=[s,u,z]
                    first,second=[(len(s),z),(s.count(u),len(s)),(s.count(u),z)][j%3]
                if family=="collections":
                    args=[v,w,z]
                    first,second=[(sum(v),z),(len(v),min(w)),(max(v),sum(w))][j%3]
                if family=="mixed":
                    args=[s,w,z,t]
                    first,second=[(s.count(t),sum(w)),(min(w),len(s)),(len(w),z)][j%3]
                if family=="delayed":
                    args=[v,z,s]
                    first,second=[(sum(v),z),(len(v),z),(len(s),min(v))][j%3]
                offset=len(v)**2 if family=="delayed" and len(v)>12 else 0
                expected=a*first+b*second+c+offset
                if any(key(args)==key(x)for x,_ in examples):continue
                examples.append([args,expected])
            yield dict(id=key([a,b,c,j,family]),rows=examples[:13]),dict(tests=examples[13:],family=family)


def prepare(label):
    owner=DATA/label
    questions=[]
    tests={}
    summary=Counter()
    for part in ("development","challenge"):
        for item in roster(part):
            root=EARLIER/part
            token=item["owner"]
            names=[root/k/(token+".json") for k in ("inputs","instrument","sealed")]
            require([sha(v) for v in names]==[item[k]for k in ("question","available","withheld")],"Producer changed")
            data=read(names[0])
            values=read(names[1])["values"]
            rows=data["examples"]+list(zip(data["queries"],values,strict=True))
            require(len(rows)==13,"Unexpected history")
            if not available(Situation(rows)):
                summary["excluded_"+part]+=1;continue
            summary["earlier_"+part]+=1
            qid=key([token,part])
            questions.append(dict(id=qid,rows=rows))
            tests[qid]=dict(family=part,earlier=item["withheld"],token=token)
    for q,r in mixed():
        questions.append(q);tests[q["id"]]=r
        summary[r["family"]]+=1
    random.Random(4244).shuffle(questions)
    require(len(questions)==len(tests)==212,"Different coverage")
    seal(owner/"observed.json",questions)
    seal(owner/"sealed.json",tests)
    seal(OUT/label/"cohort.json",summary)
    print(summary,seal(OUT/label/"start.json",spec(label)))


def spec(label):
    return dict(model=version()["local"],script=sha(__file__),contract=sha(POLICY),
                fitting=sha(DATA/label/"observed.json"),held=sha(DATA/label/"sealed.json"),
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
    rng=random.Random(902+worker)
    for k in range(worker,len(subjects),WORKERS):
        path=DATA/label/"submission"/f"{k}.json"
        if path.exists():
            require(read(path)["pin"]==saved,"Different prediction")
            continue
        row=subjects[k]
        methods=list(MODES[2:])
        rng.shuffle(methods)
        def search(mode,split=False,width=CAP):
            start=time.perf_counter()
            s=Situation(row["rows"])
            recalled,_=library.suggest(mind,s)
            result,_=plan(mind,s,"",None,recalled=recalled,budget=width,models=models,
                           quantities=mode,spread=mode in ("forward","full"),patterns="effects"if split else "off",
                           decompose="ordered"if split else "off")
            elapsed=1000*(time.perf_counter()-start)
            calc=result.rounds[-1].get("calculation",{})if result.rounds else {}
            require(result.evaluated<=width,"Cost")
            legal=[item.t.code for item in result.matches if item.t.uses and item.matches]
            return dict(program=legal[0] if legal else None,used=result.evaluated,internal=calc,ms=elapsed,
                     source=s.source,reason=result.reason)
        initial=search("off")
        results={"initial":initial,"wide":search("off",width=2*CAP)}
        for tag in methods:
            x=initial
            if not initial["program"]:
                x=search(tag,True)
                x["used"]+=initial["used"]
                x["ms"]+=initial["ms"]
            results[tag]=x
        seal(path,dict(id=row["id"],pin=saved,methods=results))
        if k//WORKERS%12==0:print(worker,k,flush=True)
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
    totals={}
    for k,item in enumerate(rows):
        challenge=held[item["id"]]
        family=challenge["family"]
        if "earlier"in challenge:
            f=EARLIER/family/"sealed"/(challenge["token"]+".json")
            require(sha(f)==challenge["earlier"],"Earlier evidence changed")
            later=read(f)
        else:later=challenge["tests"]
        path=DATA/label/"submission"/f"{k}.json"
        require(sha(path)==stamp["files"][k],"Proposal changed")
        test=item["rows"]+later
        require(len(test)==37 and len({key(v[0])for v in test})==37,"Repeated measurement")
        expected=[v[1]for v in test]
        names=tuple(f"x{j}"for j in range(len(test[0][0])))
        summary={}
        group=totals.setdefault(family,{m:Counter()for m in MODES})
        for tag,rec in read(path)["methods"].items():
            total=group[tag]
            total["uses"]+=rec["used"]
            total["ms"]+=rec["ms"]
            total["total"]+=1
            total["projections"]+=rec["internal"].get("projections",0)
            total["fitted"]+=rec["internal"].get("fitted",0)
            best=None
            if rec["program"]:
                total["proposed"]+=1
                u=Unit("compute",names,Term.read(rec["program"]),[v[0]for v in test])
                units[u.receipt()]=u
                best=u.receipt()
            summary[tag]=dict(unit=best,choice=rec["reason"],correct=False)
        answers[item["id"]]=expected
        report.append(dict(id=item["id"],group=family,outcomes=summary))
    ids=list(units);verified={};logs=[]
    for k in range(0,len(ids),10):
        batch=ids[k:k+10]
        replies,receipt=guest().evaluate([units[i]for i in batch])
        require(receipt["state"]=="ran","Missing execution")
        logs.append(receipt)
        for i,y in zip(batch,replies,strict=True):verified[i]=y
    for q in report:
        for tag,c in q["outcomes"].items():
            total=totals[q["group"]][tag]
            c["correct"]=key(verified.get(c["unit"]))==key(answers[q["id"]])
            total["passed"]+=c["correct"]
            total["wrong"]+=bool(c["unit"])and not c["correct"]
        for tag,c in q["outcomes"].items():
            t=q["outcomes"]["full"]["correct"]
            totals[q["group"]][tag]["wins_against_full"]+=c["correct"]and not t
            totals[q["group"]][tag]["losses_against_full"]+=t and not c["correct"]
    for tag in MODES:
        print(tag,{k:[v[tag]["passed"],v[tag]["wrong"]]for k,v in totals.items()},flush=True)
    print(seal(output/"result.json",dict(pin=sha(output/"submission.json"),summary=totals,tests=report,proof=logs)))


if __name__=="__main__":
    op,label=sys.argv[1:3]
    component_name(label)
    if op=="predict":predict(label,int(sys.argv[3]))
    else:{"prepare":prepare,"commit":commit,"grade":grade}[op](label)
