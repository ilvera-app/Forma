"""Independent perturbations. No access to newly generated checks during search."""
from .common_verify import items
from .common_guest import oracle,primary,measure,MODES
from .common_sources import *
from .common_strong import isolate,small,archive
from .common_reference import implementations
from forma import lab,concepts
import random,time,warnings
from collections import Counter

def draw(k,observed,exclude):
    rng=random.Random(int(key(["fresh.3",k])[:16],16))
    skip={key(x)for x,y in observed+exclude}
    novel={}
    def change(v):
        if type(v)is int:
            return rng.choice([v+rng.choice([-3,-2,-1,1,2,3]),rng.randint(-10,30),rng.randint(0,9),-v])
        if type(v)is float:return v+rng.choice([.1,-.1,.5,-.5])
        if type(v)is bool:return not v
        if type(v)is str:
            return "".join(rng.choices(v+"a1_bXY ",k=rng.randrange(1,min(30,len(v)+5))))
        if type(v)is list:
            if not v:return []
            a=v.copy()
            for _ in range(rng.randint(1,3)):
                j=rng.randrange(len(a))
                a[j]=change(a[j])
            if rng.randrange(3)==0:rng.shuffle(a)
            if rng.randrange(4)==0:a.append(rng.choice(a))
            return a
    for _ in range(260):
        xs=list(rng.choice(observed)[0])
        for j in rng.sample(range(len(xs)),rng.randint(1,len(xs))):xs[j]=change(xs[j])
        if key(xs)not in skip and small(xs):novel[key(xs)]=xs
        if len(novel)>=26:break
    return list(novel.values())

def verify(part):
    warnings.simplefilter("ignore")
    require(sha(LOCAL/"active.json")==read(OUT/"active.json")["answers"],"Unfrozen")
    t=time.perf_counter();bank={**items(),**oracle()}
    reference=implementations();obs=read(LOCAL/"visible.json");held=read(LOCAL/"held.json")
    jobs=[];owners=[]
    with zipfile.ZipFile(path(0))as z:
        nums={re.sub(r"^\d+-","",f.split("/")[-1][:-5]):str(int(f.split("/")[-1].split("-")[0]))for f in z.namelist()
           if "/problems/"in f and re.match(r"\d+-.*\.json$",f.split("/")[-1])}
    with zipfile.ZipFile(archive(0))as a,zipfile.ZipFile(archive(1))as b:
        index={f.split("/")[-1][:-3]:f for f in a.namelist()if f.endswith(".py")}
        index2={m[1]:f for f in b.namelist()if (m:=re.search(r"/solutions/(\d+)\. [^/]+/\1\.py$",f))}
        for k in sorted(bank)[part::4]:
            label=held[k]["name"];old=bank[k]
            new=draw(k,obs[k],held[k]["rest"]+old["help"]+old["unseen"])
            if len(new)<4:continue
            if held[k]["source"]=="practice":
                methods=[(s,label)for i,s in reference[label]if [i,digest(s.encode())]in old["owners"]]
                require(len(methods)==len(old["owners"]),"Wrong reference")
            else:
                n=len(obs[k][0][0])
                methods=[isolate(a.read(index[label]),n),isolate(b.read(index2[nums[label]]),n)]
                require([digest(p.encode())for p,m in methods]==old["owners"],"Changed reference")
            owners.append((k,new,len(jobs),len(methods)))
            jobs.extend((s,m,new)for s,m in methods)
    answers,r=lab.group(jobs,size=12)
    fresh={}
    for k,new,j,n in owners:
        tests=answers[j:j+n]
        if not all(key(z.calls)==key(new)and len(z.results)==len(new)for z in tests):continue
        good=[]
        for x,*vs in zip(new,*(z.results for z in tests)):
            if not all(v["ran"]for v in vs):continue
            try:y=concepts.value(vs[0]["value"])
            except (TypeError,ValueError,ArithmeticError):continue
            if all(concepts.same(y,v["value"])for v in vs):good.append([x,y])
        if len(good)>=4:fresh[k]=good
    first=primary("primary");fixed={**primary("assisted"),**read(LOCAL/"intervention.json")}
    active=read(LOCAL/"active.json");pending=[];records={}
    for k,new in fresh.items():
        arms=dict(initial=first[k]["student"],fixed=fixed[k]["student"],active=active[k]["answer"],
              simple=fixed[k]["base"],short=fixed[k]["short"],old=fixed[k]["old"])
        records[k]={m:v["text"]if v else None for m,v in arms.items()}
        cases=obs[k]+held[k]["rest"]+bank[k]["help"]+bank[k]["unseen"]+new
        for p in sorted(set(src for src in records[k].values()if src)):
            try:lab.limits(p,"compute")
            except (ValueError,SyntaxError,RecursionError):continue
            pending.append((k,p,cases))
    flags,proof=measure(pending)
    result={k:dict(n=len(fresh[k]),public=len(obs[k])+len(held[k]["rest"]),source=held[k]["source"],
       flags={m:flags.get((k,p),[])for m,p in rows.items()})for k,rows in records.items()}
    print(len(result),round(time.perf_counter()-t,1),seal(OUT/f"fresh-{part}.json",dict(script=sha(__file__),
        active=sha(OUT/"active.json"),data=seal(LOCAL/f"fresh-{part}.json",fresh),
        proof=r,runs=proof,scores=seal(LOCAL/f"fresh-scores-{part}.json",result))))

def report():
    scores={}
    for part in range(4):
        pin=read(OUT/f"fresh-{part}.json");f=LOCAL/f"fresh-scores-{part}.json"
        require(pin["scores"]==sha(f)and pin["script"]==sha(__file__),"Changed checks")
        scores.update(read(f))
    result={}
    for source in ("all","practice","challenge"):
        metrics={}
        for m in ("old","initial","simple","short","fixed","active"):
            c=Counter()
            for i,z in scores.items():
                if source!="all"and source!=z["source"]:continue
                n=z["n"];f=z["flags"][m];v=z["public"]
                c["tasks"]+=1;c["calls"]+=n;c["offers"]+=bool(f)
                if not f:continue
                c["fresh"]+=all(f[:2]+f[-n:])
                c["published_fresh"]+=all(f[:v]+f[-n:])
                c["retained"]+=all(f[:-n]);c["complete"]+=all(f)
            metrics[m]=c
        result[source]=metrics
    print(result["all"],seal(OUT/"active-scores.json",result))
if __name__=="__main__":report()if sys.argv[1]=="report"else verify(int(sys.argv[1]))
