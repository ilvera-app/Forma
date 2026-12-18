"""Active re-practice using independent public examples on training programs only."""
from evaluation.delta_practice import split,legal
from evaluation.growth_later import split as more
from evaluation.growth_holdout import split as held
from discovery.structural_growth import features,restore,D,P,np
from discovery.delta_code import execute,patch
from forma.paths import read,seal,key,sha,require
from concurrent.futures import ProcessPoolExecutor
import random,warnings

def init():
    global agent
    warnings.simplefilter("ignore")
    agent=restore()

def group(job):
    j,block=job
    path=P/f"curriculum/{j}.json"
    if path.exists():return sha(path)
    packets=[]
    for src,checks in block:
        ops=legal(src)
        rng=random.Random("another:"+key(src))
        rng.shuffle(ops)
        # Intervene on distinct sites rather than repeatedly changing the same token.
        used=set()
        programs=[src]
        for e in ops:
            if e["lo"] in used:continue
            used.add(e["lo"])
            programs.append(patch(src,[e]))
            if len(programs)==8:break
        packets.append([(p,checks)for p in programs])
    results=iter(execute(sum(packets,[])))
    selected=[]
    for packet in packets:
        orig=next(results)
        observed=[next(results)for _ in packet[1:]]
        if not orig or not all(orig[0]):continue
        for (src,checks),bad in zip(packet[1:],observed):
            if not bad or all(bad[0]):continue
            ops=legal(src)
            if not ops:continue
            x=features(src,bad,ops)
            score=agent.rank(x)
            order=np.argsort(-score)
            ids=list(order[:8])
            remaining=[int(i)for i in order[8:]]
            rng=random.Random(key(src)+"explore")
            rng.shuffle(remaining)
            ids.extend(remaining[:8])
            selected.append((src,bad,[ops[i]for i in ids],checks))
            if len(selected)>=16:break
        if len(selected)>=16:break
    jobs=[(patch(src,[op]),checks)for src,_,ops,checks in selected for op in ops]
    outcomes=iter(sum((execute(jobs[t:t+48])for t in range(0,len(jobs),48)),[]))
    rows=[]
    for src,bad,ops,checks in selected:
        replies=[next(outcomes)for _ in ops]
        rows.append(dict(source=src,baseline=bad,actions=ops,outcomes=[r[0]if r else None for r in replies]))
    return seal(path,rows)

if __name__=="__main__":
    warnings.simplefilter("ignore")
    original=split()
    later=more()
    public=held()
    require(key(original)==read(D.parent/"delta-v1/practice.json")["tasks"]and key(later)==read(D.parent/"delta-v1/later.json")["tasks"],"changed pool")
    rows=original+later
    require(not {key(q)for q in rows}&{key(q)for q in public},"overlap")
    random.Random(775).shuffle(rows)
    seal(D/"curriculum.json",dict(pool=key(rows),model=sha(D/"fit.json"),code=sha(__file__),n=len(rows)))
    with ProcessPoolExecutor(4,initializer=init)as pool:log=list(pool.map(group,enumerate([rows[i:i+6]for i in range(0,len(rows),6)])))
    seal(D/"curriculum-lock.json",log)
