"""Controlled learning from an integer history alone. Scoring lives in motion_judge."""
from __future__ import annotations

from collections import Counter
import itertools
from pathlib import Path
import random
import sys
import time

from forma import induction,motion,quality,concepts,python_edge,imagine,targets
from forma.motion import Machine,fit,Outside
from forma.concepts import arg,Term
from forma.joint import Joint
from forma.paths import canonical,HOME,MODELS,STATE,key,sha,read,seal,require

N=240
FOLDS=4
CACHE=STATE/"motion"
OUT=HOME/"results"/"motion"


def manifest():
    from forma import loop
    return dict(code={p.__name__:sha(p.__file__)for p in (induction,motion,concepts,python_edge,
                targets,quality,imagine,loop)},script=sha(__file__),contract=sha(Path(__file__).with_name("MOTION_TRIAL.md")),
               mind=sha(MODELS/"whole.npz"),baseline=sha(MODELS/"generalize.npz"))


def draw(r):
    return r.choice([-1,0,1])


def vector(n,r):
    return [draw(r)for i in range(n)]


def generate():
    roster=[]
    for i,(width,degree,_)in enumerate(itertools.product(range(1,6),range(3),range(16))):
        rng=random.Random(27761+71*i)
        hidden=dict(first=vector(width,rng),coefficients=[[vector(width,rng)for j in range(width)]
                       for k in range(degree+1)],original=vector(width,rng),revised=vector(width,rng))
        tests=random.Random(300021+97*i)
        words=[[tests.randint(-2,2)for _ in range(13+n%12)]for n in range(24)]
        require(len(set(map(tuple,words)))==24,"Repeated probe")
        row=dict(index=i,source=seal(CACHE/"hidden"/(str(i)+".json"),hidden),
                  grade=seal(CACHE/"unseen"/(str(i)+".json"),words))
        roster.append(row)
    require(len(roster)==N,"Count")
    print(seal(OUT/"start.json",dict(roster=roster,manifest=manifest())),flush=True)


def oracle(w,truth,role):
    # Independent generator. No Machine or proposal weights here.
    st=truth["first"]
    for x in w:
        updated=[0]*len(st)
        for k,m in enumerate(truth["coefficients"]):
            for i,a in enumerate(st):
                for j,b in enumerate(m[i]):
                    updated[j]+=a*b*(x**k)
        st=updated
    return sum(a*b for a,b in zip(st,truth[role],strict=True))


def access(i,source):
    hidden=read(CACHE/"hidden"/(str(i)+".json"))
    require(source==sha(CACHE/"hidden"/(str(i)+".json")),"Different world")
    def answer(batch):
        values=[oracle(w,hidden,"original")for w in batch]
        return values,key(["oracle",source,batch,values])
    def later():
        r=random.Random(31)
        observations=[]
        for n in range(9):
            word=tuple(r.randint(-2,2)for _ in range(n))
            observations.append((word,oracle(word,hidden,"revised")))
        return observations
    return answer,later


def scalar(data):
    # Previous result and constant, same maximum polynomial degree.
    table=dict(data)
    if ()not in table:return None
    for degree in range(3):
        x=[]
        y=[]
        for w in table:
            if not w or w[:-1]not in table:continue
            x.append([a*w[-1]**k for k in range(degree+1)for a in (table[w[:-1]],1)])
            y.append([table[w]])
        if not x:continue
        z=fit(x,y)
        if z is None:continue
        tables=[[[z[k*2][0],0],[z[k*2+1][0],int(k==0)]]for k in range(degree+1)]
        m=Machine.from_rational([table[()],1],tables,[1,0])
        if all(m.solve(w)==label for w,label in table.items()):return m
    return None


def simple(m,examples):
    if not m:return None
    x=[(m.solve(w),1)for w,_ in examples]
    y=[(v,)for _,v in examples]
    coeff=fit(x,y)
    if coeff is None:return None
    if m.width>=motion.LIMIT:return None
    n=m.width
    c=[[[*row,0]for row in mat]+[[0]*n+[int(k==0)*m.divisor]]for k,mat in enumerate(m.coefficients)]
    dense=[a*coeff[0][0]/m.scale for a in m.readout]+[coeff[1][0]]
    out,d=motion.fixed(dense)
    return Machine((*m.first,1),tuple(tuple(tuple(x)for x in t)for t in c),m.divisor,out,d)


def previous(learner,rows):
    subset=list(rows)[:128]
    if not subset:return None
    situation=imagine.Situation([([list(w)],label)for w,label in subset])
    a,_=quality.plan(learner,situation,"",None,budget=420,models=(quality.default_models()[0],learner.branch("survive")))
    return a.matches[0].t if a.matches else None


def offer(label,procedure,*args):
    start=time.perf_counter()
    reason=None
    t=None
    try:
        v=procedure(*args)
        if isinstance(v,Machine):v=v.as_term(arg(0))
        if v:
            c=Term.read(v.code)
            program=python_edge.definition("observe",("events",),c)
            t=dict(term=c.code,source=program)
    except (Outside,ValueError,TypeError,ArithmeticError,IndexError)as e:
        reason=type(e).__name__+": "+str(e)[:100]
    return dict(unit=t,reason=reason,ms=round(1000*(time.perf_counter()-start),5),name=label)

def recover(i):
    path=CACHE/"initial"/(str(i)+".json")
    a=read(path)["arms"]["learned"]["unit"]
    return motion.unpack(Term.read(a["term"]).atom)if a else None


def predict(stage,index):
    protocol=read(OUT/"start.json")
    require(manifest()==protocol["manifest"],"Implementation changed")
    learner=Joint()
    for j,item in enumerate(protocol["roster"][index::FOLDS]):
        i=item["index"]
        record=CACHE/stage/(str(i)+".json")
        if record.exists():
            require(read(record)["pinned"]==sha(OUT/"start.json"),"Different trial")
            continue
        direct,later=access(i,item["source"])
        results={}
        if stage=="initial":
            start=time.perf_counter()
            m,meta,t=induction.acquire(direct)
            elapsed=1000*(time.perf_counter()-start)
            results["learned"]=offer("learned",lambda:m)
            results["learned"]["ms"]+=elapsed
            rows=list(t.known.items())
            results["scalar"]=offer("scalar",scalar,rows)
            results["prior"]=offer("prior",previous,learner,rows)
            meta["input"]=key(rows)
            meta["longest"]=max(len(w)for w,_ in rows)
            require(meta["longest"]<13,"Touched long evaluation region")
        elif stage=="transfer":
            rows=later()
            m=recover(i)
            other=recover((i-1)%N)
            wrong=[(w,z)for (w,y),(_,z)in zip(rows,rows[1:]+rows[:1],strict=True)]
            for label,history,calls in [("transfer",m,rows),("shift",m,wrong),("foreign",other,rows)]:
                results[label]=offer(label,lambda:history and induction.project(history,calls))
            results["scalar"]=offer("scalar",simple,m,rows)
            results["fresh"]=offer("fresh",scalar,rows)
            results["prior"]=offer("prior",previous,learner,rows)
            meta=dict(input=key(rows),supplied=len(rows),same=key(m.tag)if m else None,
                      wrong=key(other.tag)if other else None)
        else:raise ValueError(stage)
        seal(record,dict(index=i,pinned=sha(OUT/"start.json"),arms=results,experiments=meta))
        if (j+1)%15==0:print(stage,index,j+1,flush=True)
    require(manifest()==protocol["manifest"],"Program changed during assessment")


def commit():
    require(manifest()==read(OUT/"start.json")["manifest"],"New implementation")
    seals={}
    for phase in ("initial","transfer"):
        seals[phase]=[sha(CACHE/phase/(str(i)+".json"))for i in range(N)]
    return seal(OUT/"decisions.json",dict(pin=sha(OUT/"start.json"),submissions=seals))


if __name__=="__main__":
    if sys.argv[1]=="generate":generate()
    if sys.argv[1]in ("initial","transfer"):predict(sys.argv[1],int(sys.argv[2]))
    if sys.argv[1]=="commit":print(commit())
