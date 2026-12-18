"""Post-selection falsification of a surprising archived result. Never imported during training."""
from .common_sources import *
from .common_guest import primary
from .common_verify import items
from forma import lab,concepts as c,unified_search as u,unified,unified_inquiry as q
import random,itertools,operator,functools,ast

def exhaustive(nums):
    return sum(functools.reduce(operator.xor,group,0)for width in range(len(nums)+1)
               for group in itertools.combinations(nums,width))

def main():
    held=read(LOCAL/"held.json")
    sid=next(i for i,v in held.items()if v["name"]=="sum-of-all-subset-xor-totals"and i in items())
    require(sha(LOCAL/"active.json")==read(OUT/"active.json")["answers"],"Unfrozen")
    archived=read(LOCAL/"active.json")[sid]
    answer=archived["answer"];t=c.Term.read(answer["term"]);source=answer["text"]
    require(source==u.print_program(t,1),"Wrong program")
    shown=read(LOCAL/"visible.json")[sid];extra=items()[sid]
    pool=extra["help"]+extra["unseen"]
    lesson=shown+[pool[e["j"]]for e in archived["log"]]
    agent=unified.Student()
    rebuilt=q.inquire(agent,shown,[x for x,y in pool],lambda j:pool[j][1])
    require(key(rebuilt)==key(archived),"Active replay diverged")
    controls=[]
    for n in (2,3,len(lesson)):
        subset=lesson[:n]
        z=agent.decide(subset)
        candidates,_=q.derive(agent,subset)
        simple,cost=u.search(subset)
        def position(ts):return ts.index(t)+1 if t in ts else None
        controls.append(dict(rows=n,untrained=position(simple),untrained_count=len(simple),
                ranked=position([r for r,p in candidates]),learned_count=len(candidates),
                shortest=z["short"]["term"]if z["short"]else None))
    fragments=[p.code for p in t.parts()if p.size>=3 and p.identity in agent.roots]
    trace=read(LOCAL/"trace.json")
    hits=sum(any(t.identity==c.Term.read(code).identity for code in r["terms"])for r in trace.values())
    require(not hits,"Formula seen in training")
    blocked={key(x)for x,y in shown+held[sid]["rest"]+pool}
    for i in range(4):blocked.update(key(x)for x,y in read(LOCAL/f"fresh-{i}.json").get(sid,[]))
    rng=random.Random(184904)
    small=[list(v)for width in range(1,6)for v in itertools.product(range(1,5),repeat=width)]
    samples=small+[[rng.randint(1,20)for _ in range(w)]for w in range(1,13)for _ in range(90)]
    samples.extend([[v]*n for n in range(1,13)for v in (1,20)])
    clean={key([v]):v for v in samples if key([v])not in blocked}
    expected=[([v],exhaustive(v))for v in clean.values()]
    require(all(c.same(t.solve(x),y)for x,y in expected),"Internal counterexample")
    proof=[]
    for j in range(0,len(expected),100):
        batch=expected[j:j+100]
        calls=[[lab.literal(a)for a in x]for x,y in batch]
        (r,),receipt=lab.execute([source],"compute",calls,exact_types=True,mode="exact")
        require(r.source==digest(source.encode())and key(r.calls)==key(calls),"Wrong execution")
        require(len(r.results)==len(batch)and all(v["ran"]and v["value"]==lab.literal(y)for v,(x,y)in zip(r.results,batch)),"Disproof or missing check")
        proof.append(receipt)
    report=dict(script=sha(__file__),original=sha(OUT/"active.json"),task=sid,source=source,
               active=archived["log"],controls=controls,fragments=fragments,training_hits=hits,
               small=len([v for v in small if key([v])not in blocked]),n=len(expected),
               subsets=sum(2**len(v)for v in clean.values()),receipts=proof,evidence=key(expected))
    print(controls,fragments,len(expected),report["subsets"],seal(OUT/"witness.json",report))
if __name__=="__main__":main()
