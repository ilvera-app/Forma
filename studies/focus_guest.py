"""Run every frozen candidate under restricted Python, with exact comparisons."""
import sys,time,warnings
from forma import lab,apprentice as a
from forma.paths import *
from .focus_sources import OUT,LOCAL
from .instruments import unwrap

def check(part):
    warnings.simplefilter("ignore")
    start=time.perf_counter()
    fixed=read(OUT/"coding-freeze.json")
    require(sha(LOCAL/"code.json")==fixed["submissions"]and sha(OUT/"data.json")==fixed["data"],"Changed")
    data=read(OUT/"data.json")
    for tag in ("later","visible"):
        require(sha(LOCAL/(tag+".json"))==data[tag],"Evidence mismatch")
    tests=read(LOCAL/"later.json")
    visible=read(LOCAL/"visible.json")
    answers=read(LOCAL/"code.json")
    require(all(set(s)==set(tests)==set(visible)for s in answers.values()),"Missing submissions")
    records={};proof=[]
    for i,k in enumerate(sorted(tests)[part::4]):
        programs=sorted({t for z in answers.values()for t in z[k]["programs"]})
        cases=visible[k]+tests[k]["later"]
        records[k]={}
        if not programs:continue
        args=[[lab.literal(a)for a in x]for x,y in cases]
        replies,receipt=lab.execute(programs,"compute",args,mode="exact",size=24,exact_types=True)
        proof.append(receipt)
        for t,r in zip(programs,replies,strict=True):
            require(r.source==digest(t.encode())and key(r.calls)==key(args),"Source mismatch")
            hits=[]
            for (_,y),v in zip(cases,r.results):
                try:actual=unwrap(v["value"])if v["ran"]else None
                except (ValueError,TypeError,KeyError,IndexError):actual=None
                hits.append(a.same(y,actual))
            records[k][t]=hits if len(hits)==len(cases)else [False]*len(cases)
        if i%10==0:print(part,i,len(programs),round(time.perf_counter()-start,1),flush=True)
    print(seal(OUT/f"guest-{part}.json",dict(grade=sha(__file__),freeze=sha(OUT/"coding-freeze.json"),
            runs=proof,results=seal(LOCAL/f"checks-{part}.json",records))))

if __name__=="__main__":check(int(sys.argv[1]))
