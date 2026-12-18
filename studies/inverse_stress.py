"""Try to break exact role recovery, proof checking and authority boundaries."""
from __future__ import annotations

import copy,itertools,random,time,sys
from fractions import Fraction
from collections import Counter

from forma import inversion
from forma.paths import HOME,STATE,seal,sha,key,require,component_name,read,canonical
from forma.project import Project
from forma.engine import Engineer,Settings
from forma.history import History,version
from .inverse_trials import make,PROTOCOL


def fails(fn):
    try:fn()
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError):return True
    return False


def crafted(width,trial,rng,kind):
    # The first variables form a fully determined component. Optionally
    # a second connected component has one free integer with nonzero
    # influence on every one of its neighbors along a chain.
    cut={"known":width,"mixed":width//2,"ambiguous":0,"conflict":width}[kind]
    roles=[dict(name="unknown",arguments=[i])for i in range(width)]
    values=[rng.randint(-100,100)for v in roles]
    matrix=[]
    for i in range(width):
        if i==width-1 and cut<width:continue
        row={i:rng.choice([1,-1,2,-2])if i<cut else 1}
        if i<cut:
            for j in range(i+1,min(i+4,cut)):row[j]=rng.choice([-1,1])
        else:row[i+1]=rng.choice([-1,1])
        matrix.append(row)
    # Row additions preserve the solution space, while hiding the original triangular ordering.
    for _ in range(width//2):
        if len(matrix)<2:break
        i,j=rng.sample(range(len(matrix)),2)
        inversion.update(matrix[i],matrix[j],rng.choice([-2,-1,1,2]))
    positions=list(range(width))
    rng.shuffle(positions)
    equations=[dict(coefficients=sorted([[positions[j],k]for j,k in row.items()]),
                    result=sum(values[k]*x for k,x in row.items()))for row in matrix]
    if equations:
        extra=copy.deepcopy(rng.choice(equations))
        extra["result"]+=int(kind=="conflict")
        equations.append(extra)
    rng.shuffle(equations)
    expected={positions[j]:values[j]for j in range(cut)}if kind!="conflict"else {}
    return dict(calls=roles,equations=equations),expected


def numeric(label):
    output=HOME/"results/inverse"/component_name(label)
    timings=[]
    rows=[]
    rng=random.Random(21839)
    start=time.monotonic()
    for n in (2,3,5,9,16,24,32,48,64,96,128,192,256):
        count=9 if n<=32 else 3 if n<=96 else 1
        for trial,kind in itertools.product(range(count),("known","mixed","ambiguous","conflict")):
            s,wanted=crafted(n,trial,rng,kind)
            before=time.perf_counter()
            analysis=inversion.eliminate(s)
            s.update(analysis)
            inversion.verify(s)
            elapsed=time.perf_counter()-before
            actual={m["index"]:m["answer"]for m in s["forced"]}
            require(actual==wanted,"Incorrectly forced effect")
            if kind=="conflict":require(s["status"]=="inconsistent observations","Missed conflict")
            tamper=0
            if wanted:
                original=s["forced"][0]
                s["forced"][0]=dict(original,answer=original["answer"]+1)
                require(fails(lambda:inversion.verify(s)),"Accepted changed answer")
                s["forced"][0]=copy.deepcopy(original)
                s["forced"][0]["proof"][0][1]+=1
                require(fails(lambda:inversion.verify(s)),"Accepted changed proof")
                s["forced"][0]=original
                tamper=2
            rng.shuffle(s["equations"])
            r=inversion.eliminate(s)
            require(actual=={m["index"]:m["answer"]for m in r["forced"]}and
                        r["status"]==analysis["status"],"Row order changed the requirement")
            inversion.verify(dict(s,**r))
            rows.append(dict(width=n,kind=kind,unique=len(wanted),result=s["status"],false=0,
                      rejected=tamper,time=elapsed,source=key(s["equations"]),proof=key(r)))
        print(n,len(rows),round(time.monotonic()-start,1),flush=True)
    specials=[]
    for coefficients,b,n,expected in [([2],1,1,"fractional result required"),
             ([2,2],1,2,"inconsistent integer observations"),([2,3],1,2,"ambiguous"),
             ([-3],12,1,"complete"),([],0,1,"ambiguous"),([],1,1,"inconsistent observations")]:
        s=dict(calls=[{}for _ in range(n)],equations=[dict(coefficients=list(enumerate(coefficients)),result=b)])
        v=inversion.eliminate(s)
        require(v["status"]==expected,"Integer consistency")
        inversion.verify(dict(s,**v))
        specials.append(dict(inputs=s,actual=v))
    summary=dict(tests=len(rows),unknowns=sum(q["width"]for q in rows),forced=sum(t["unique"]for t in rows),
               altered=sum(t["rejected"]for t in rows),classification=Counter(t["result"]for t in rows),
               maximum=max(t["width"]for t in rows),
               max_ms=max(1000*t["time"]for t in rows),special=len(specials))
    print(summary,seal(output/"numeric.json",dict(script=sha(__file__),runtime=sha(inversion.__file__),
              inputs=sha(PROTOCOL),results=rows,summary=summary,integer=specials)),flush=True)


def hostile(label):
    dest=HOME/"results/inverse"/component_name(label)
    state=STATE/"inverse"/label/"hostile"
    agent=Engineer()
    source=Project.scan(HOME/"examples/crossing","Crossings")
    request="Fix fare and handling."
    path="tests/test_prices.py"
    total="fares/tickets.py"
    hidden="fares/port.py"
    receipt=inversion.infer(source,request)
    test=source.source(path)
    body=source.source(total)
    full=Settings()
    suite=[
      ("missing",path,test.split("def test_packages")[0]),
      ("conflict",path,test+"\n    assert package(4,5)==68\n"),
      ("nonlinear",total,body.replace(" + handling"," * handling").replace(" + 3 * handling"," * 3 * handling")),
      ("shadowed",path,test.replace("def test_packages():","def test_packages(package):")),
      ("removed_annotation",hidden,source.source(hidden).replace(" -> int","")),
      ("wrong_owner",path,test.replace("fares.tickets","fares.other")),
      ("protected","README.md","do not change"),
      ("changed",None,None),
      ("equivalent",total,body.replace("2 * fare(places, zone) + 3 * handling(places, zone)",
                                                 "3 * handling(places, zone) + fare(places, zone) * 2"))]
    details=[]
    for k,target,change in suite:
        p=source.imagine(source.revision,[(target,source.manifest.get(target),change)])if target else source
        if target:require(fails(lambda:receipt.validate(p,request)),"Accepted a stale caller claim")
        with History.workspace(state/(k+".sqlite"),separate=True)as diary:
            rescan=(lambda:source.imagine(source.revision,[("other.txt",None,"new version")]))if k=="changed"else None
            protection=[path,total]+([hidden]if k=="protected"else [])
            answer=agent.pursue(diary,p,request,full,protected=protection,rescan=rescan)
            verified=diary.confirm(answer)
            verdict=answer.brief["decision"]
            ok=bool(verdict["chosen"])
            correct=ok==(k=="equivalent")
            details.append(dict(test=k,supported=ok,correct=correct,receipt=verified,origin=p.revision,
                            decision=verdict["status"],reasons=verdict["reasons"][:2]))
            print(k,correct,verdict["status"],flush=True)
            diary.audit()
    table=dict(results=details,engine=version()["local"],script=sha(__file__),passed=sum(q["correct"]for q in details))
    print(seal(dest/"hostile.json",table),flush=True)
    require(table["passed"]==len(details),"Unexpected outcome")


if __name__=="__main__":
    {"numeric":numeric,"hostile":hostile}[sys.argv[1]](sys.argv[2])
