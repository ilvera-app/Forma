"""An isolated evidence owner for functions previously excluded due to sparse examples."""
import zipfile,random,sys,warnings,time
from collections import defaultdict,Counter
from forma.paths import *
from forma import lab,concepts as c
from .common_data import valid
from .common_sources import LOCAL as PREV
from .falsify_sources import path,PINS,LOCAL as EARLY
from .falsify_data import extract
from .focus_stress_v2 import standalone

OUT=HOME/"results/carry/sparse"
LOCAL=STATE/"carry/sparse"
REPO="TheAlgorithms/Python"

def novel(i,rows):
    rng=random.Random(int(key(["v2-new",i])[:13],16))
    seen={key(x)for x,y in rows};out=[]
    def changed(v,others):
        if type(v)is int:
            w=rng.choice([v+1,v-1,rng.randint(-8,25),0,1,-v,rng.randint(1,9)])
            if min(others)>=0:w=abs(w)
            if min(others)>0:w=max(1,w)
            return w
        if type(v)is float:return v+rng.choice([.5,-.5,.1,-.1,1.])
        if type(v)is bool:return not v
        if type(v)is str:
            return "".join(rng.choices(v+" abcXYZ1_/",k=rng.randrange(1,min(26,len(v)+6))))
        if type(v)is list:
            if not v:return []
            a=list(v)
            for _ in range(rng.randint(1,3)):
                j=rng.randrange(len(a));a[j]=changed(a[j],[a[j]])
            if rng.randrange(3)==0:rng.shuffle(a)
            if rng.randrange(3)==0:a.append(rng.choice(a))
            if rng.randrange(4)==0:a=a[:-1]
            return a
    for _ in range(250):
        xs=list(rng.choice(rows)[0])
        for j in rng.sample(range(len(xs)),rng.randint(1,len(xs))):
            xs[j]=changed(xs[j],[x[j]for x,y in rows if type(x[j])is type(xs[j])])
        h=key(xs)
        if h not in seen:out.append(xs);seen.add(h)
        if len(out)==40:break
    return out

def small(v):
    if type(v)is list:return len(v)<=32 and all(small(x)for x in v)
    if type(v)is str:return len(v)<=80
    return abs(v)<=1000

def prepare():
    warnings.simplefilter("ignore")
    prior={tuple(r["source"])for r in read(EARLY/"verification.json").values()}
    grouped=defaultdict(lambda:defaultdict(dict));bad=set()
    blocked={key(r)for rows in read(PREV/"fit.json").values()for r in rows}
    for owner,sig,x,y in extract():
        if owner[0]!=REPO or owner in prior:continue
        try:
            if not valid(x,y):continue
        except (ValueError,TypeError,ArithmeticError):continue
        g=grouped[owner][sig]
        if key(x)in g and not c.same(g[key(x)][1],y):bad.add((owner,sig))
        g[key(x)]=[x,y]
    jobs={};seen=set();counts=Counter()
    with zipfile.ZipFile(path(REPO))as z:
        files={f.split("/",1)[1]:f for f in z.namelist()if "/"in f}
        for owner,groups in sorted(grouped.items()):
            sig=min(groups,key=lambda k:(-len(groups[k]),len(k)))
            rows=list(groups[sig].values())
            if not len(rows)==1 or (owner,sig)in bad:continue
            counts["sparse"]+=1
            if not all(small(x)for x,y in rows)or any(key(r)in blocked for r in rows):continue
            stamp=key(sorted(key(r)for r in rows))
            if stamp in seen:continue
            seen.add(stamp)
            i=key(["carry",owner,sig]);rows.sort(key=lambda r:key([i,r[0]]))
            try:code=standalone(z.read(files[owner[1]]),owner[2])
            except (TypeError,ValueError,SyntaxError,KeyError,RecursionError):continue
            xs=[x for x in novel(i,rows)if small(x)]
            if len(xs)<16:continue
            jobs[i]=dict(source=owner,examples=rows,inputs=xs,body=code)
    jobs={i:jobs[i]for i in sorted(jobs)[:128]}
    print(counts,len(jobs),seal(OUT/"protocol.json",dict(script=sha(__file__),contract=sha(HOME/"studies/CARRY_PARTIAL.md"),
           archive=sha(path(REPO)),revision=PINS[REPO],fit=sha(PREV/"fit.json"),counts=counts,n=len(jobs),
           jobs=seal(LOCAL/"owner.json",jobs))))

def observe(part):
    warnings.simplefilter("ignore")
    jobs=read(LOCAL/"owner.json")
    ids=sorted(jobs)[part::4];tasks=[]
    for i in ids:
        r=jobs[i];tasks.append((r["body"],r["source"][2],[x for x,y in r["examples"]]+r["inputs"]))
    actual={};runs=[]
    for off in range(0,len(ids),32):
        block=tasks[off:off+32]
        replies,cost=lab.group(block,size=10);runs.append(cost)
        for k,r,(src,name,calls)in zip(ids[off:off+32],replies,block,strict=True):
            require(r.source==digest(src.encode())and key(r.calls)==key(calls),"Wrong function")
            shown=jobs[k]["examples"]
            if len(calls)!=len(r.results)or not all(v["ran"]and c.same(v["value"],y)for v,(x,y)in zip(r.results,shown)):continue
            extra=[]
            for x,v in zip(jobs[k]["inputs"],r.results[len(shown):],strict=True):
                try:
                    if v["ran"]and valid(x,v["value"]):extra.append([x,v["value"]])
                except (TypeError,ValueError,ArithmeticError):pass
            actual[k]=extra
        print(part,off,len(actual),flush=True)
    print(seal(OUT/f"owner-{part}.json",dict(script=sha(__file__),runs=runs,observations=seal(LOCAL/f"calls-{part}.json",actual))))

def combine():
    jobs=read(LOCAL/"owner.json")
    fit=read(PREV/"fit.json")
    blocked={key(r)for rows in fit.values()for r in rows}
    inputs={key(x)for rows in fit.values()for x,y in rows}
    visible={};hidden={};pool={};seen=set();n=0
    for part in range(4):
        f=LOCAL/f"calls-{part}.json"
        require(sha(f)==read(OUT/f"owner-{part}.json")["observations"],"Evidence changed")
        for i,r in read(f).items():
            n+=1
            extra=sorted([t for t in r if key(t)not in blocked],key=lambda t:key(["order",i,t[0]]))
            if len(extra)<16:continue
            rows=jobs[i]["examples"]+extra
            signature=key(sorted(key(t)for t in rows))
            if signature in seen:continue
            seen.add(signature)
            visible[i]=rows[:8];hidden[i]=dict(rows=rows[8:],fresh=all(key(x)not in inputs for x,y in rows),
                 varying=len(set(key(y)for x,y in rows))>1,source=jobs[i]["source"])
    hashes={str(step):seal(LOCAL/f"visible-{step}.json",{k:v[:step]for k,v in visible.items()})for step in (2,4,8)}
    print(n,len(visible),sum(len(v["rows"])for v in hidden.values()),seal(OUT/"split.json",dict(n=len(visible),
         reproduced=n,protocol=sha(OUT/"protocol.json"),shown=hashes,hidden=seal(LOCAL/"later.json",hidden))))
if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="prepare":prepare()
    elif cmd=="combine":combine()
    else:observe(int(cmd))
