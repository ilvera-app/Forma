"""Adversarial checks on the scope of conditional recovery."""
from evaluate import D,simulator,encode,label_names,audit,ACTIONS,Counter,math,json
from recover import recover,bits
import itertools

def coverage(width,estimate):
    p,n=estimate
    free=list(bits(((1<<width)-1) ^ (p|n)))
    yield p
    if not free:return
    yield p|sum(free)
    for shift in range((len(free)-1).bit_length()):
        selected=sum(b for j,b in enumerate(free) if (j>>shift)&1)
        yield p|selected
        yield p|(sum(free)^selected)

def guarded(context,width,hint,read,*,bound=None,pairs=False):
    if (type(bound)!=int or bound not in (0,1) or len(context)!=3 or not all(context)):
        return None,[],'no support'
    used=set()
    trace=[]
    cache={}
    class Stop(Exception):pass
    def read_once(plan):
        obj=read(context,plan)
        if not obj or len(obj)!=4:raise Stop('missing')
        ctx,asked,source,vote=obj
        if ctx!=context or asked!=plan or not source or source in used or type(vote)!=bool:
            raise Stop('unbound or repeated')
        used.add(source)
        trace.append(obj)
        return vote
    def judge(plan):
        nonlocal bound
        if plan not in cache:
            value=read_once(plan)
            if bound and read_once(plan)!=value:
                value=read_once(plan)
                bound=0
            cache[plan]=value
        return cache[plan]
    try:
        result=recover(width,*hint,judge)
        estimate=result['estimate']
        if pairs and estimate is not None:
            if not all(judge(x) for x in coverage(width,estimate)):
                return None,trace,'new interaction'
        return estimate,trace,result['status']
    except Stop as e:return None,trace,str(e)

def fixture(judge,faults=(),corrupt=None):
    counter=itertools.count()
    def read(ctx,plan):
        i=next(counter)
        if corrupt=='missing':return None
        return (ctx if corrupt!='stale' else ctx[:-1]+('other',),
                plan if corrupt!='plan' else plan^1,'repeat' if corrupt=='duplicate' else str(i),
                judge(plan)^(i in faults))
    return read

def run():
    assert __debug__
    _,rows=audit()
    totals=Counter()
    for j,((names,f,t,labels),row) in enumerate(zip(label_names(),rows,strict=True)):
        space=[str(i)+action for i in range(len(names)) for action in ACTIONS]
        target=encode(labels,space)
        estimate=encode(row['interpretations'][2],space)
        judge=simulator(target)
        ctx=('archive',str(j),'base')
        def ask(*args,bound=1,pairs=False):
            return guarded(ctx,len(space),estimate,fixture(judge,*args),bound=bound,pairs=pairs)
        exact,clean,_=ask()
        assert exact==target
        totals['clean']+=len(clean)
        totals['triple']+=len(clean)//2*3
        for position in range(len(clean)):
            x,trace,_=ask((position,))
            assert x==target
            totals['protected_paths']+=1
            totals['protected_calls']+=len(trace)
            totals['triple_calls']+=len(clean)//2*3
            if position<len(clean)//2:
                guess,_,_=ask((position,),bound=0)
                totals['unprotected_'+('withheld' if guess is None else 'correct' if guess==target else 'wrong')]+=1
        for issue in ('stale','plan','missing','duplicate'):
            assert ask((),issue)[0] is None
            totals['refusal']+=1
        assert ask(bound=None)[0] is None
        totals['refusal']+=1
        x,trace,_=ask(bound=0,pairs=True)
        assert x==target
        totals['paired_calls']+=len(trace)
    # Exhaustively check all positions and pair values up to the largest supported alphabet.
    verified=0
    for n in range(2,37):
        masks=list(coverage(n,(0,0)))
        for a,b in itertools.combinations(range(n),2):
            assert {(m>>a&1,m>>b&1) for m in masks}=={(0,0),(0,1),(1,0),(1,1)}
            verified+=4
    ctx=('test','subject','base')
    def challenge(hint,verify,fail=()):
        x,trace,why=guarded(ctx,2,hint,fixture(verify,fail),bound=1,pairs=True)
        return dict(outcome=x,calls=len(trace),reason=why)
    # Equality restricts the predicted cube in the first case and strictly expands it in the second.
    equal=lambda x:x==0 or x==3
    broad=challenge((0,0),equal)
    narrow=challenge((0,3),equal)
    assert broad['outcome'] is None and narrow['outcome']==(0,3) and equal(3)
    # Two equal, incorrect votes can falsely rule out the empty plan.
    shared=challenge((0,0),simulator((0,0)),(0,1))
    assert shared['outcome'] not in (None,(0,0))
    return dict(schedules=totals,free_pair_assignments=verified,detected=broad,undetected=narrow,
                bound_violated=shared,observations='simulated only',permission=None,release=False)

if __name__=='__main__':
    data=run()
    print(data)
    path=D/'guards.json'
    text=json.dumps(data,indent=2)
    if path.exists():assert path.read_text()==text
    else:path.write_text(text)
