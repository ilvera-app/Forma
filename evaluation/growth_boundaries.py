"""Post-lock challenge of the single differential success. No solver updates."""
from evaluation.growth_cases import get,P,D
from evaluation.growth_run import ARMS
from discovery.field_think import normalize
from discovery.field_grade import batch
from forma.paths import read,sha,seal,require,key
import math,itertools,ast
def main():
    row=next(r for r in read(D/"scores.json")["rows"]if r["updated"]["strict"])
    i=row["i"]
    job=read(D/"harvest.json")["jobs"][i]
    spec=get(job)
    f=P/f"proposals/{i}.json"
    require(sha(f)==read(D/"lock.json")["outputs"][read(D/"public.json")["jobs"].index(i)],"lock")
    answers=read(f)["results"]
    before=spec["source"]
    after=before|spec["changes"]
    cases=[]
    for n in range(6):
        pool="abcde"[:n]
        for r in range(-1,9):
            count=math.comb(n+r-1,r)if n>0 and r>=0 else int(not r)
            for index in sorted({-count-1,-count,-1,0,1,count//2,count-1,count}):
                cases.append([pool,r,index])
    plans=[dict(setup="import more_itertools as mi",expr=f"mi.nth_combination_with_replacement({p!r}, {r}, {j})")for p,r,j in cases]
    def behavior(files,edit=None):
        out=[]
        for j in range(0,len(plans),100):
            for value in batch(files,plans[j:j+100],edit):
                v=normalize(value)
                if v and v[0]=="value":v=[v[0],v[1],ast.literal_eval(v[2])]
                out.append(v)
        return out
    truth=behavior(after)
    oracle=[]
    for pool,r,j in cases:
        try:oracle.append(["value","tuple",list(itertools.combinations_with_replacement(pool,r))[j]])
        except (ValueError,IndexError)as e:oracle.append(["error",type(e).__name__])
    require(truth==oracle,"reference and independent standard library disagree")
    cache={}
    summary={}
    for arm in ["before"]+ARMS:
        edit=None if arm=="before"else answers[arm]["edit"]
        if key(edit)not in cache:cache[key(edit)]=behavior(before,edit)
        out=cache[key(edit)]
        summary[arm]={}
        for name,ids in [("all",list(range(len(cases)))),("empty",[j for j,t in enumerate(cases)if not t[0]]),
                        ("nonempty",[j for j,t in enumerate(cases)if t[0]])]:
            summary[arm][name]=dict(n=len(ids),passed=sum(out[j]==truth[j]for j in ids),missing=sum(out[j]is None for j in ids))
    print(summary)
    seal(D/"boundaries.json",dict(summary=summary,commit=row["commit"],cases=cases,source=sha(__file__)))
if __name__=="__main__":main()
