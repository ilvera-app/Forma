"""Independent reference semantics and failure injection. All seeds are fixed."""
import random,itertools,sys,time,psutil
from concurrent.futures import ThreadPoolExecutor
from core import *
def fail(f):
    try:f()
    except Reject:return
    raise AssertionError('unsafe acceptance')
def src(kind='observed'):return Node('source',(),kind)
def edit(w,changes):w.commit(w.propose(changes,'replay'))
def reference(nodes,x):
    val=[];deps=[]
    for i,(op,a,p) in enumerate(nodes):
        r=a
        if op=='source':v=x[i]
        elif op=='select':
            k=a[1] if val[a[0]] else a[2]
            v=val[k];r=(a[0],k)
        elif op in ('all','any'):
            z=[val[k] for k in a];stop=op=='any'
            if stop in z:r=a[:z.index(stop)+1];v=stop
            else:v=None if None in z else not stop
        elif op=='eq':
            l,u=[val[k] for k in a];v=None if None in (l,u) else l==u
        elif op=='gate':v=val[a[0]] is True
        else:raise AssertionError(op)
        val.append(v);deps.append(r)
    return val,deps
def compare(w,x):
    v,r=reference(w.nodes,x)
    assert w.values==v and w.reads==r
    if w.strategy=='active':
        index=[set() for _ in v]
        for j,deps in enumerate(r):
            for i in deps:index[i].add(j)
        assert w.subs==index
def guards():
    nodes=[src(),src(),src(),Node('select',(0,1,2)),Node('gate',(3,)),src('preference')]
    w=World(nodes,{0:True,1:True,2:True,5:'quiet'})
    t=w.ticket(4);edit(w,[(5,'loud')]);assert w.current(t)
    edit(w,[(0,False)]);assert not w.current(t) and w.values[4] and 2 in w.trace(4) and 1 not in w.trace(4)
    t=w.ticket(4);edit(w,[(1,False)]);assert w.current(t)
    edit(w,[(2,True)]);assert not w.current(t)
    edit(w,[(2,None)]);fail(lambda:w.ticket(4))
    old=w.dump();edit(w,[(2,True)]);new=w.ticket(4)
    alt=World.load(old);edit(alt,[(2,True)]);assert not alt.current(new)
    fail(lambda:alt.commit(w.propose([(2,False)],'different branch of log')))
    assert World.load(w.dump()).current(new)
    b=w.fork();fail(lambda:b.ticket(4))
    fail(lambda:w.commit(b.propose([(2,False)],'imagined')))
    fail(lambda:w.commit(World(nodes,w.initial).propose([(1,True)],'foreign')))
    fail(lambda:w.commit(w.propose([(3,False)],'forged output')))
    for kind in ('intent','model','assumption','preference'):
        fail(lambda:World([src(),src(kind),Node('select',(0,0,1)),Node('gate',(2,))],{0:True,1:True}))
    fail(lambda:World([Node('select',(1,2,3))],{}))
    fail(lambda:World([src(),Node('any',(1,))],{0:False}))
    before=w.dump()
    fail(lambda:w.commit(w.propose([(2,False)],'first'),w.propose([(2,True)],'second')))
    fail(lambda:edit(w,[(0,True),(1,'invalid guard')]))
    assert w.dump()==before and w.current(new)
    compare(w,{i:w.values[i] for i in w.initial})
    print('PASS provenance switch, stale authority, branch isolation, trust, cycle, atomic rollback, divergent histories')
def divergent():
    a=World([src(),src(),Node('gate',(1,))],{0:0,1:False})
    b=World.load(a.dump())
    common=a.propose([(0,3)],'shared')
    a.commit(common,a.propose([(1,True)],'source A'))
    b.commit(common,b.propose([(1,True)],'source B'))
    assert a.values==b.values and a.version(1)!=b.version(1)
    assert not b.current(a.ticket(2))
    fail(lambda:b.commit(a.propose([(0,2)],'foreign')))
    fail(lambda:a.ticket(-1))
    assert World.load(a.dump()).current(a.ticket(2))
    print('PASS same-first-write divergent batch regression')
def concurrent():
    w=World([src(),src(),Node('eq',(0,1))],{0:0,1:0})
    w.commit(w.propose([(0,3)],'left'),w.propose([(1,3)],'right'))
    assert w.values[2]
    def try_commit(t):
        try:w.commit(t);return True
        except Reject:return False
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i in range(1000):
            plans=[w.propose([(0,2*i+j)],'compete') for j in (0,1)]
            assert sum(pool.map(try_commit,plans))==1
    assert w.revision==1001
    print('PASS 1000 two-writer rounds, 1000 stale proposals rejected, disjoint batch committed')
def boolean():
    N=[src() for _ in range(5)]+[Node('all',(0,1,2)),Node('any',(1,2,3)),Node('select',(4,5,6)),Node('gate',(7,))]
    states=[dict(enumerate(t)) for t in itertools.product([False,True,None],repeat=4) for flag in [0] for t in [t+(False,),t+(True,)]]
    w=World(N,states[0])
    count=0
    for a in states:
        for b in states:
            edit(w,a.items());edit(w,b.items());compare(w,b);count+=1
    print('PASS',len(states),'ternary/Boolean states,',count,'ordered transitions')
def random_graphs():
    forks=0
    for seed in range(20):
        rng=random.Random(92001+seed);x={i:rng.choice([True,False]) for i in range(20)}
        nodes=[src() for _ in x]
        for j in range(20,160):
            op=rng.choice(['select','all','any','eq','gate'])
            nodes.append(Node(op,tuple(rng.sample(range(j),dict(select=3,all=4,any=4,eq=2,gate=1)[op]))))
        ws=[World(nodes,x,k) for k in World.strategies];w=ws[-1]
        saved=[]
        for i in range(500):
            changes=[(k,rng.choice([True,False])) for k in rng.sample(range(20),rng.choice([1,1,2,4,10,20]))]
            x.update(changes)
            for s in ws:edit(s,changes)
            compare(w,x)
            for s in ws[:-1]:assert (s.values,s.reads,s.stamps)==(w.values,w.reads,w.stamps)
            if i%10==0:
                before=w.dump();f=w.fork()
                edit(f,[(0,not x[0])]);compare(f,{**x,0:not x[0]})
                assert w.dump()==before and World.load(f.dump()).parent is not None
                forks+=1
            if i in (0,249,499):saved.append((i+1,x.copy()))
        for rev,prior in saved:compare(World.load(w.dump(),rev),prior)
    print('PASS 10000 random batches, 4 engines, 160 nodes each, 1600000 reference values and read sets,',forks,'forks, 60 historical restores')
if __name__=='__main__':
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    assert __debug__;start=time.perf_counter()
    guards();divergent();concurrent();boolean();random_graphs()
    print('seconds',round(time.perf_counter()-start,3))
