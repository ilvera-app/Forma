"""Learner process. Receives only measurements and frozen learned libraries via standard input."""
import json,sys,time
from . import growth_strong as strong
from forma.paths import key,canonical,require
from forma import growing_language as g,latent_algebra as a


def train(data):
    archive=[]
    for pairs in data['archive']:
        token=g.learn([(5,pairs)])
        if token:g.validate(token,{})
        archive.append(token)
    all_rules=[]
    library=set()
    links=[]
    for stream in data["bulk"]:
        found=a.induce({tuple(w):y for w,y in stream})
        if not found:
            all_rules.append(None)
            continue
        t,out,depth=found
        all_rules.append(dict(delta=t,output=out,depth=depth))
        a.factors(t,library,links)
    return dict(archive=archive,roots=all_rules,tables=sorted(library,key=lambda t:(len(t),t)),links=links)


def table(t):return tuple(map(tuple,t))


def build(data):
    roots=set(table(r['delta']) for r in data["roots"] if r)
    composite={h for h,c,p in data["links"]}
    atoms={table(t) for t in data["tables"] if key(t) not in composite}
    history={table(x["code"]["delta"])for x in data["archive"] if x}
    basis=atoms|history
    def fixed(xs):return {t:() for t in xs}
    return dict(small=fixed(a.blind()),flat=fixed(a.trajectory(32)|a.blind()),whole=fixed(roots|history),
                parts=fixed(basis|roots),once=a.catalogue(basis,1),recursive=a.catalogue(basis,2))


def send(x):print(canonical(x).decode(),flush=True)


if __name__=="__main__":
    data=json.loads(input())
    if "bulk" in data:send(train(data))
    else:
        start=time.perf_counter_ns()
        banks=build(data)
        groups=strong.library()
        send(dict(counts={k:len(v) for k,v in banks.items()},build=time.perf_counter_ns()-start))
        for line in sys.stdin:
            trials=json.loads(line)
            evidence={tuple(x):y for x,y in trials}
            result={}
            for arm,bank in banks.items():
                start=time.perf_counter_ns()
                result[arm]=a.solve(bank,evidence)
                result[arm]['ns']=time.perf_counter_ns()-start
            start=time.perf_counter_ns()
            result["privileged"]=strong.scratch(groups,evidence)
            result["privileged"]["ns"]=time.perf_counter_ns()-start
            send(result)
