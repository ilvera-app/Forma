"""Fresh requests after graph lock. Never time a result cache or reuse a scored goal."""
import json,random,sys,time,zlib,statistics
from forma import reflex,dynamics as d
from forma.paths import *
from . import intuition_owner as owner
OUT=owner.ROOT/"warm"


def needs(rng,m,x,j):
    q=m.advance(x)
    future=tuple(rng.choices(range(3),k=rng.randint(1,3)))
    if j%4==0:
        # Some arbitrary conjunctions are impossible. Retain the no-plan decisions.
        return (d.Need("here",(),(rng.randrange(4),)),d.Need("test",future,(rng.randrange(4),),bool(j%8)))
    dist={q:0}
    for depth in range(1,6):
        for v in list(dist):
            for r in m.transitions[v]:dist.setdefault(r,depth)
    labels={}
    for v,n in dist.items():labels.setdefault((m.output[v],m.forecast(future,v)),n)
    choices=[y for y,n in labels.items() if n>=2] or list(labels)
    now,later=rng.choice(choices)
    return (d.Need("here",(),(now,)),d.Need("test",future,(later,)))


def trial(i,lock):
    p=owner.ROOT/"mixed"/f"{i:02}.z"
    require(sha(p)==lock["archives"][str(i)],"Changed graph")
    records=json.loads(zlib.decompress(p.read_bytes()))
    packet=records["teacher"]["packet"]
    if not packet["model"] or packet["conflicts"]:return dict(device=i,held=True)
    env=owner.device("mixed",i)
    graph=d.Dynamics.restore(packet["model"])
    clock=time.perf_counter_ns
    cold=clock()
    index=reflex.Index(graph)
    cost=clock()-cold
    # Compile before drawing any new requests. Recheck all stored input-output rows.
    require(all(graph.forecast(x)==y for x,y in packet["records"]),"Invalid premise")
    excluded={tuple(x) for item in records.values()for x,y in item["packet"]["records"]}
    rng=random.Random(616038+i)
    paths=d.judge_paths(3,64,seed=2380888+i,shortest=34,longest=44,excluded=excluded)
    jobs=[([x],needs(rng,env,x,j),range(3)) for j,x in enumerate(paths)]
    funcs=dict(original=lambda *args:d.policy(graph,*args),compiled=index.policy,
               bfs=lambda *args:reflex.simple(graph,*args))
    timers={n:[] for n in funcs}
    baseline=None
    for _ in range(3):
        names=list(funcs)
        rng.shuffle(names)
        for name in names:
            fn=funcs[name]
            start=clock()
            replies=[fn(*job) for job in jobs]
            timers[name].append(clock()-start)
            comparable=[{k:v for k,v in reply.items() if k!="visited"} for reply in replies]
            if baseline is None:baseline=comparable
            require(comparable==baseline,"Plan, scope, outcome or ordering changed")
    offered=correct=0
    for (starts,requirements,_),reply in zip(jobs,baseline):
        if reply["plan"]:
            offered+=1
            correct+=int(d.enact(env.forecast,starts[0],reply,requirements)["passed"])
    fallback=0
    for starts,terms,allowed in jobs[:4]:
        for args in (dict(throughout=terms[:1]),dict(max_work=2),dict(limit=0)):
            p=d.policy(graph,starts,terms,allowed,**args)
            r=index.policy(starts,terms,allowed,**args)
            require(p["plan"]==r["plan"] and p["unresolved"]==r["unresolved"],"Fallback mismatch")
            fallback+=1
        for a,b,c in ((starts*2,terms,allowed),(starts,terms,(2,0)),
                      (starts,[d.Need("long",(0,1,2,0),(0,))],allowed)):
            require(d.policy(graph,a,b,c)==index.policy(a,b,c),"Special contract changed")
            fallback+=1
    return dict(device=i,held=False,compile=cost,timers=timers,counts={n:int(statistics.median(v))
        for n,v in timers.items()},requests=len(paths),correct=correct,wrong=offered-correct,
        abstained=len(paths)-offered,alternate_contracts=fallback,
        inputs=key([[x,[n.report() for n in ns]]for x,ns,_ in jobs]),plans=key(baseline))


def main():
    lock=read(owner.ROOT/"mixed/lock.json")
    seal(OUT/"before.json",dict(script=sha(__file__),planner=sha(reflex.__file__),source=key(lock)))
    rows=[trial(i,lock) for i in range(96)]
    seal(OUT/"scores.json",rows)
    ok=[v for v in rows if not v["held"]]
    report={k:sum(r[k] for r in ok) for k in ("requests","correct","wrong","abstained","alternate_contracts","compile")}
    report.update(timing={n:sum(r["counts"][n] for r in ok) for n in ("original","compiled","bfs")},
                  models=len(ok),unavailable=len(rows)-len(ok))
    seal(OUT/"summary.json",report)
    print(report)

if __name__=="__main__":main()
