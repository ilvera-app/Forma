"""An untouched second split and separate known-task reanalysis."""
from .carry_data import OUT,LOCAL
from concurrent.futures import ProcessPoolExecutor
from forma import continuum as core,unified,lab
from .common_guest import measure
from .focus_grade import pairs
from forma.paths import *
from collections import Counter
import sys,time,warnings

def init():
    global agent,stamp
    agent=unified.Student()
    stamp=core.stamp()
def work(payload):
    k,rows,history=payload
    start=time.perf_counter()
    a=core.advance(agent,k,rows,None,stamp)
    middle=time.perf_counter()
    b=a if history is None else core.advance(agent,k,rows,history["persistent"]["state"],stamp)
    return dict(scratch=a,persistent=b,seconds=[middle-start,time.perf_counter()-middle])
def predict(n):
    f=folder/f"visible-{n}.json"
    require(sha(f)==read(out/"split.json")["shown"][str(n)],"Input drift")
    inputs=read(f);prior={}
    if n>2:
        prev=folder/f"frontier-{n//2}.json"
        require(sha(prev)==read(out/f"frontier-{n//2}.json")["states"],"Previous state")
        prior=read(prev)
    with ProcessPoolExecutor(4,initializer=init)as p:
        answers=dict(zip(inputs,p.map(work,[(k,r,prior.get(k))for k,r in inputs.items()]),strict=True))
    print(n,len(answers),seal(out/f"frontier-{n}.json",dict(script=sha(__file__),engine=core.stamp(),
          states=seal(folder/f"frontier-{n}.json",answers))))
def assess():
    warnings.simplefilter("ignore")
    trials={}
    for n in (2,4,8):
        f=folder/f"frontier-{n}.json";pin=read(out/f"frontier-{n}.json")
        require(sha(f)==pin["states"]and pin["engine"]==core.stamp(),"Policy changed")
        trials[n]=read(f)
    require(sha(folder/"later.json")==read(out/"split.json")["hidden"],"Evidence")
    later=read(folder/"later.json");obs=read(folder/"visible-8.json")
    jobs=[]
    for k in later:
        for p in sorted({z[k][tag]["proposal"]for z in trials.values()for tag in ("scratch","persistent")if z[k][tag]["proposal"]}):
            lab.limits(p,"compute")
            jobs.append((k,p,obs[k]+later[k]["rows"]))
    scores,proof=measure(jobs)
    report={};detail={}
    for n,results in trials.items():
        data={};hits={}
        for tag in ("scratch","persistent"):
            z=Counter();hits[tag]=[]
            for k,record in results.items():
                card=record[tag];src=card["proposal"];f=scores.get((k,src),[])
                good=bool(f and all(f))
                hits[tag].append(good)
                z.update(n=1,offers=int(bool(src)),correct=int(good),wrong=int(bool(src)and not good),
                         retained=int(card["retained"]and good),after_hold=int(card["after_hold"]and good),
                         made=int(card["made"]and good),rejected=card["lost"],attempts=card["attempts"])
                detail.setdefault(k,{})[str(n)+tag]=good
            data[tag]=z
        data["paired"]=pairs(hits["persistent"],hits["scratch"])
        report[str(n)]=data
    print(report["8"],seal(out/"frontier-grades.json",dict(script=sha(__file__),results=report,proof=proof,details=detail)))
if __name__=="__main__":
    folder,out=(LOCAL/"sparse",OUT/"sparse")if sys.argv[1]=="new"else(LOCAL,OUT)
    if sys.argv[2]=="grade":assess()
    else:predict(int(sys.argv[2]))
