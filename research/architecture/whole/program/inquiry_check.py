"""Independent small worlds, counterexamples and exact minimization checks for inquiry."""
from inquiry import *
from source import D,sha
from partition import put
from witness import Plan,Physical
def all_strategies(weights,assignments):
    # Enumerate first choice and every output-contingent tuple of second choices.
    n=len(weights)
    def score(groups):
        mass={}
        for i,k in enumerate(groups):mass[k]=max(weights[i],mass.get(k,0.))
        return sum(mass.values())
    first=max(score(row)for row in assignments)
    size=0;best=0.
    for a in assignments:
        for second in itertools.product(assignments,repeat=1+max(a)):
            size+=1
            best=max(best,score([(a[i],second[a[i]][i])for i in range(n)]))
    return size,first,best

def exhaustive(rng):
    nonmyopic=count=seen=0;worst=0.
    for j in range(250):
        n=rng.randrange(2,7)
        weights=[rng.uniform(.1,2.)for _ in range(n)]
        assignment=[tuple(rng.randrange(3)for _ in range(n))for i in range(4)]
        classes=list(map(group_by_answer,assignment))
        actual=optimize(weights,classes,2)
        qty,first,best=all_strategies(weights,assignment)
        count+=qty
        full=bit(n)-1
        worst=max(worst,abs(actual[full,1][0]-first),abs(actual[full,2][0]-best))
        assert worst<1.e-10
        choice=actual[full,1][1]
        greedy=sum(actual[m,1][0]for m in classes[choice])if choice>=0 else first
        nonmyopic+=int(greedy<best-1.e-10)
        seen+=1
    return dict(panels=seen,strategies=count,worst=worst,strict_advantages=nonmyopic)
def corruptions(rng):
    n=0;cases=0;substitutes=0;tied=0;physical=0
    with Physical()as db:
        for trial in range(90):
            t=('real','text','real')
            def plan():
                field=rng.randrange(3)
                mode=rng.choice((0,3))if field==1 else rng.randrange(6)
                f=[]
                for k,ty in enumerate(t):
                    if k==field or rng.random()>.5:continue
                    f.append((k,0,rng.choice(('a','b')))if ty=='text'else(k,rng.randrange(3),float(rng.randrange(8))))
                return Plan(field,mode,tuple(f))
            proposals=[plan()for i in range(7)]
            if trial%3==0:proposals[-1]=proposals[0]
            tests=Book(t,proposals,[rng.uniform(.1,1.) for _ in proposals],trial)
            for x,y in zip(tests.x,tests.y):
                db.replace(t,x)
                for p,v in zip(tests.plans,y,strict=True):
                    assert db.run(p)==v;physical+=1
            for i,label in enumerate(tests.plans):
                accepted=next(group for group in tests.anonymous if group&bit(i))
                expected=tests.best(accepted)
                profile=list(tests.profiles[i])
                assert tests.decode(profile)==(expected,accepted)
                tied+=int(accepted.bit_count()>1)
                for j,u in enumerate(profile):
                    for z in {w[j] for w in tests.profiles}|{('invalid',),None}:
                        v=profile.copy()
                        v[j]=z
                        assert tests.decode(v)==(expected,accepted)
                        substitutes+=1
                for a,b in pairs(len(profile)):
                    v=profile.copy();v[a]=v[b]=None
                    assert tests.decode(v,errors=0)==(expected,accepted)
                    cases+=1
                n+=1
    return dict(plans=n,ambiguous=tied,alterations=substitutes,two_erased=cases,physical=physical)
def counterexample():
    one=Plan(0,0,())
    another=Plan(0,0,((1,1,.5),))
    omitted=Plan(0,0,((1,2,7.),))
    b=Book(('real','real'),[one,another],[.7,.3],0)
    # The finite questions can be answered like one of the proposed plans, yet another has different behavior.
    actual=[value(b.x[k],omitted)for k in b.inspections]
    chosen,which=b.decode(actual)
    assert chosen>=0 and certificate(b.types,b.plans[chosen],omitted)is not None
    return dict(actual_outside=True,reported_index=chosen,questions=len(actual),
                counterexample=certificate(b.types,b.plans[chosen],omitted))
if __name__=='__main__':
    assert __debug__
    rng=random.Random(5991)
    r=dict(optimality=exhaustive(rng),code=corruptions(rng),missing=counterexample(),source=sha(D/'inquiry.py'),
           tests=sha(D/'inquiry_check.py'))
    print(r)
    put(D/'inquiry-check.json',r)
