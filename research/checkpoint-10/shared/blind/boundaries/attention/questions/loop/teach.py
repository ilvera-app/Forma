from evaluate import locked
from repair import *
from design import points
import repair as student

def random_repair(world,target,episode,budget=4):
    # Same replacement code as the solver arm. Replace its witness with an
    # ordinary new input. Future random inputs are independent of solver points.
    _,X,Q=grids(world.d)
    rng=np.random.default_rng(233+world.d)
    extra=iter(points(world.d,budget+1,rng,set(map(tuple,np.vstack([X,Q])))))
    def randcheck(d,t,e):
        status,q=check(d,t,e)
        if status=='refuted':return status,list(map(int,next(extra)))
        return status,q
    original=student.check
    try:
        student.check=randcheck
        return student.repair(world,target,episode,budget)
    finally:student.check=original

def teach(source,events,worlds,tag):
    logs={};controls={}
    for i,ep in events.items():
        if not ep['accept']:continue
        *_,d,t=source[int(i)]
        h=repair(worlds[d],t,ep)
        logs[i]=h
        if h[0][1]=='refuted':
            controls[i]=random_repair(worlds[d],t,ep)
    print(tag,'before after',Counter((h[0][1],h[-1][1]) for h in logs.values()),flush=True)
    print(tag,'random on refuted',Counter(h[-1][1] for h in controls.values()),flush=True)
    print(tag,'targeted only, random only',sum(logs[i][-1][1]=='proved' and h[-1][1]!='proved' for i,h in controls.items()),sum(logs[i][-1][1]!='proved' and h[-1][1]=='proved' for i,h in controls.items()),flush=True)
    (ROOT/(tag+'-teaching.json')).write_text(json.dumps([logs,controls]))
    active={str(i):h[-1][0] for i,h in logs.items() if h[-1][1]=='proved'}
    previous=digest(ROOT/'memory.json')
    (ROOT/(tag+'-delta.json')).write_text(json.dumps(dict(parent=previous,additions=active)))
    assert digest(ROOT/'memory.json')==previous
    return logs

def main():
    from forecast import memories
    test,logs,p=locked()
    old={d:World(d) for d in range(2,6)}
    ids={i for rows in read(ROOT/'provisional.json').values() for i,e in rows}
    teach(read(P/'all.json'),{i:ep for i,ep in read(ROOT/'events.json') if i in ids},old,'school')
    worlds={d:World(d,x) for d,x in memories()['learned'].items()}
    cases=teach(test,logs['learned-loop'],worlds,'test')
    for i,h in cases.items():
        if len(h)>1 and h[-1][1]=='proved':
            print('example',i,test[int(i)],h);break
if __name__=='__main__':
    with threadpool_limits(limits=1):main()
