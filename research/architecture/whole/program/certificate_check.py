"""Independent SQLite and analytic stress of the universal candidate test."""
from certificate import *
from witness import certificate as separate_pair,Plan,Physical
from witness_check import programs
from source import D,sha
from partition import put
from collections import Counter
import itertools,random
def finite():
    result=Counter()
    with Physical()as db:
        for t in (('real',),('text','text'),('real','text'),('real','real'),('text','text','real')):
            bank=list(programs(t))
            for p in bank:
                study=design(t,[p])
                for q in bank:
                    matches=True
                    for example,expected in study[0]:
                        db.replace(t,example)
                        measured=db.run(q)
                        assert measured==value(example,q)
                        result['queries']+=1
                        if measured!=expected:matches=False
                    total=separate_pair(t,p,q) is None
                    assert matches==total,(p,q)
                    result['ordered_pairs']+=1
                    result['accepted']+=int(total)
                    result['same_class_different_expression']+=int(total and p!=q)
                    if total:continue
                    # A dishonest reply on the first distinguishing example may imitate the proposal.
                    which=next(i for i,(r,y) in enumerate(study[0]) if value(r,q)!=y)
                    def false(rows,slot):
                        if slot==0 and rows==study[0][which][0]:return study[0][which][1]
                        return value(rows,q)
                    report=assess(study,false,True)
                    assert report['selected'] is None
                    result['false_confirmation_prevented']+=1
    return dict(result)

def stress():
    rng=random.Random(3661)
    examples=(math.nextafter(0,1),math.nextafter(4.,-math.inf),0.,1.,-4.,LIMIT,-LIMIT,
              math.nextafter(LIMIT,0.),math.nextafter(-LIMIT,0.),4.,3.)
    result=Counter()
    for _ in range(12000):
        n=rng.choice((1,2,3,7,10,31,128))
        t=tuple(rng.choice(('real','text'))for i in range(n))
        def draw():
            c=rng.randrange(n)
            a=rng.randrange(6)if t[c]=='real'else rng.choice((0,3))
            tests=[]
            for j in rng.sample([k for k in range(n)if c!=k],rng.randint(0,min(4,n-1))):
                tests.append((j,rng.randrange(3),rng.choice(examples))if t[j]=='real'else
                             (j,0,rng.choice(('a','','possible_a','possible_b','é','🍇','a\x00z'))))
            return Plan(c,a,tuple(sorted(tests)))
        p,q=draw(),draw()
        book=design(t,[p])
        if book[0]is None:
            result['unsatisfiable']+=1
            continue
        def ask(r,k):return value(r,q)
        responses=assess(book,ask)
        assert (responses['selected']==0)==(separate_pair(t,p,q)is None)
        assert assess(book,lambda r,k:value(r,p))['selected']==0
        assert assess(book,lambda r,k:None)['selected']is None
        result['compared']+=1
        result['max_questions']=max(result['max_questions'],len(book[0]))
        result['max_rows']=max(result['max_rows'],sum(len(r)for r,x in book[0]))
    return dict(result)

def outside():
    p=Plan(0,0,())
    scheme=design(('real','real'),[p])
    def exception(rows,slot):
        # A hole (not equal to three) is a union of two intervals, excluded by the proof.
        return value([row for row in rows if row[1]!=3.],p)
    assert assess(scheme,exception,True)['selected']==0
    trap=((11.,3.),)
    assert exception(trap,0)!=value(trap,p)
    return dict(passed_all=True,input=trap,expected=value(trap,p),different=exception(trap,0))
if __name__=='__main__':
    assert __debug__
    result=dict(finite=finite(),random=stress(),outside_domain=outside(),source=sha(D/'certificate.py'),
                 proof=sha(D/'certificate.md'),checks=sha(D/'certificate_check.py'))
    print(result,flush=True)
    put(D/'certificate-check.json',result)
