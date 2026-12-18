from collections import Counter
from . import adaptive_owner as a,operation_owner as o
from forma.paths import *
from .horizon_sources import OUT


def audit():
    for src in (a,o):
        require(read(src.D/"before.json")["sources"]==src.sources(),"Modified study")
        for i,h in read(src.D/"lock.json").items():
            require(sha(src.D/f"{int(i):04}.json")==h,"Changed prediction")
    r=read(o.D/"scores.json")
    diff=read(o.D/"contrast.json")
    counts=Counter()
    for i,(case,check)in enumerate(zip(r,diff["rows"],strict=True)):
        require(case["index"]==check["id"]==i,"Misaligned examples")
        counts["tasks"]+=1
        counts["same_verdict"]+=case["status"]["adaptive"]==case["status"]["wide"]
        if case["status"]["adaptive"]=="pass":
            counts["first"]+=1
            if check["arms"]["adaptive"]=="pass":
                counts["strong"]+=1
                counts["meaningful"]+=check["arms"]["unchanged"]=="wrong"
    artifact=dict(cases=counts,development=sha(OUT/"wiring.json"),full=sha(a.D/"scores.json"),
                  partial=sha(o.D/"scores.json"),contrast=sha(o.D/"contrast.json"),
                  chronology=[sha(a.D/"before.json"),sha(o.D/"before.json")])
    seal(OUT/"pilot-audit.json",artifact)
    print(counts)


if __name__=="__main__":audit()
