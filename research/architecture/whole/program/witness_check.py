"""Independent finite truth tables and cross-engine tests for small witnesses."""
import itertools,random,sys,math,json
from collections import Counter
from witness import Plan,parse,certificate,Physical,value,clean,Unsupported,artifact,typed
from source import D,sha
from partition import put
def programs(t):
    for i,k in enumerate(t):
        atoms=[]
        for j,s in enumerate(t):
            if i==j:continue
            bank=[(j,a,z) for z in [0.,1.]for a in [0,1,2]]if s=='real'else [(j,0,x) for x in ('a','b')]
            atoms.append([None,*bank])
        for a in range(6)if k=='real' else (0,3):
            for parts in itertools.product(*atoms):
                yield Plan(i,a,tuple(f for f in parts if f is not None))

def finite(t,db):
    bank=list(programs(t))
    rows=list(itertools.product(*[(-1.,0.,.5,1.,2.) if z=='real' else ('a','b','c') for z in t]))
    tables=[()]+[(x,)for x in rows]+list(itertools.combinations_with_replacement(rows,2))
    decisions=[[] for p in bank]
    for data in tables:
        db.replace(t,data)
        for i,p in enumerate(bank):
            out=db.run(p)
            assert out==value(data,p)
            decisions[i].append(out)
    counts=Counter()
    for i,j in itertools.combinations_with_replacement(range(len(bank)),2):
        w=certificate(t,bank[i],bank[j],db)
        assert (w is None)==(decisions[i]==decisions[j]),(bank[i],bank[j],w)
        counts[str(len(w))if w is not None else 'equivalent']+=1
    return dict(plans=len(bank),databases=len(tables),queries=len(bank)*len(tables),
                pairs=sum(counts.values()),results=counts)
def stress(db):
    rng=random.Random(3017)
    edges=(sys.float_info.max,-sys.float_info.max,math.nextafter(0.,1.),5.,-4.,1.e-100,0.,math.nextafter(2.0,math.inf))
    strings=['a','b','item_0','item_1','',"' and\n!",'é','🤔','a\0b']
    counts=Counter()
    for i in range(6000):
        t=[rng.choice(('text','real'))for j in range(rng.randint(1,16))]
        def proposal():
            a=rng.randrange(len(t)); op=rng.randrange(6)if t[a]=='real'else rng.choice((0,3))
            tests=[]
            for j,k in enumerate(t):
                if j==a or rng.random()>.43:continue
                tests.append((j,rng.randrange(3),rng.choice(edges)) if k=='real'else (j,0,rng.choice(strings)))
            return Plan(a,op,tuple(tests))
        p,q=proposal(),proposal()
        witness=certificate(t,p,q,db)
        counts[str(len(witness)) if witness is not None else 'equivalent']+=1
        assert certificate(t,p,p,db) is None
        assert (certificate(t,q,p,db) is None)==(witness is None)
    return counts

def checks(db):
    t=('real','text','real')
    assert typed('real','81,77,00,000')==817700000.
    assert typed('real','2.')==2.
    for value0 in ['1,3,5,8','nan','Infinity','10.2.3',None,math.inf,True,{},'--8','2e900']:
        try:typed('real',value0)
        except Unsupported:pass
        else:raise AssertionError(value0)
    for p in [Plan(1,5,()),Plan(0,-1,()),Plan(True,1,()),Plan(-2,3,()),Plan(0,0,((0,0,2.),)),
              Plan(0,1,((1,1,'x'),)),Plan(0,0,((1,0,'a'),(1,0,'b'))),Plan(2,7,())]:
        try:artifact(t,p)
        except Unsupported:pass
        else:raise AssertionError(p)
    raw="text ' ?? ; ** -- "
    ask=Plan(2,1,((1,0,raw),))
    stmt,params=artifact(t,ask)
    assert raw not in stmt and params==(raw,)
    db.replace(t,clean(t,[[7,raw,116],[11,'else',20]]))
    assert db.run(ask)==(116.,)
    x,y=Plan(0,3,()),Plan(2,3,())
    assert x!=y and certificate(t,x,y,db) is None
    assert len(certificate(t,Plan(0,4,()),Plan(0,5,()),db))==2
    for p in [Plan(0,0,((2,1,sys.float_info.max),)),Plan(0,0,((2,2,-sys.float_info.max),))]:
        assert certificate(t,p,Plan(0,0,((2,1,sys.float_info.max),)),db) is None
    near=math.nextafter(1.,math.inf)
    assert certificate(t,Plan(0,4,((2,2,near),)),Plan(0,4,((2,2,1.),)),db) is not None

if __name__=='__main__':
    assert __debug__
    with Physical() as db:
        checks(db)
        stats={'-'.join(t):finite(t,db) for t in (('real',),('text','text'),('real','text'),('real','real'),('text','text','real'))}
        print(stats,flush=True)
        other=stress(db)
        print(other,flush=True)
        put(D/'witness-check.json',dict(finite=stats,stress=other,program=sha(D/'witness.py'),test=sha(D/'witness_check.py')))
