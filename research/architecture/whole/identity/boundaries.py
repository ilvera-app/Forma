"""Independent finite checks. No external program outputs or labels."""
from itertools import product,combinations
from random import Random
from time import perf_counter
from collections import Counter
import numpy as np
from relation import Local,possible,codes,decode,forward,inverse,fit
from design import D,N,read,sha,save

def brute(n,model,observed,bad):
    states=[]
    # Enumerate assignments using separate coordinates and truth indexing.
    for s in product((False,True),repeat=n):
        errors=0
        for f,b in zip(model,observed):
            if f is None or b is None:continue
            k=0
            for i in reversed(f.args):k=k*2+s[i]
            errors+=int((f.truth//(2**k))%2!=b)
        if errors<=bad:states.append(s)
    if not states:return None
    return tuple(sum((1<<j)for j,b in enumerate(zip(*states)) if set(b)=={v}) for v in (1,0))

def verify():
    spec=read(D/'design.json')
    assert all(sha(D/f)==h for f,h in spec['sources'].items())
    stats=Counter()
    queries=tuple(spec['query']['separated'])
    # Exhaustive decoding with an erasure and a different flipped bit, including cases with just one error.
    start=perf_counter()
    words=codes(N,queries)
    lengths=Counter((k^l).bit_count()for k,l in combinations(words,2))
    assert min(lengths)>=4 and len(possible(N))==236
    for f,k in zip(possible(N),words):
        for erasure in (0,*(1<<j for j in range(len(queries)))):
            for fault in (0,*(1<<j for j in range(len(queries)))):
                if erasure and erasure==fault:continue
                q=decode(N,queries,k^fault,((1<<len(queries))-1)^erasure,1)
                assert q==(f,)
                stats['calibration_cases']+=1
    # Distinct functions, including arbitrary local tables with omitted participants.
    for n in range(1,7):
        grid=range(1<<n)
        images={tuple(f(x)for x in grid)for f in possible(n)}
        truth=set()
        for degree in range(0,min(2,n)+1):
            for args in combinations(range(n),degree):
                local=list(product((0,1),repeat=degree))
                for values in product((0,1),repeat=len(local)-1):
                    table=dict(zip(local,(0,*values)))
                    truth.add(tuple(table[tuple(x//2**i%2 for i in args)]for x in grid))
        assert images==truth and len(images)==len(possible(n))
        stats['family_members_checked']+=len(truth)
    # Exhaustive every triple with replacement at n=2 and every pair at n=3, including missing channels.
    for n,degree in [(2,3),(3,2)]:
        for model in product(possible(n),repeat=degree):
            for bits in product((None,0,1),repeat=degree):
                for bad in range(2):
                    p=inverse(n,model,bits,bad)
                    assert p==brute(n,model,bits,bad)
                    stats['small_exhaustive']+=1
                    stats['small_impossible']+=int(p is None)
    # Randomly repeat or drop channels, mix genuine and independently generated readings.
    rng=Random(882018)
    for i in range(3800):
        n=rng.randrange(1,10)
        state=rng.getrandbits(n)
        model=rng.choices([None,*possible(n)],k=rng.randrange(0,22))
        observed=[rng.choice([0,1,None])if f is None or rng.random()<(0.2 if i%2 else 1)else f(state)for f in model]
        for bad in range(2):
            v=inverse(n,model,observed,bad)
            ref=brute(n,model,observed,bad)
            assert v==ref
            stats['sampled_queries']+=1
            stats['sampled_impossible']+=int(v is None)
    timing={}
    for n in (10,32,64,128):
        span=[]
        for i in range(50):
            model=rng.choices(possible(n),k=n*4)
            x=rng.getrandbits(n)
            start_inversion=perf_counter()
            c=inverse(n,model,forward(model,x))
            span.append(1000*(perf_counter()-start_inversion))
            assert c is not None and not c[0]&~x and not c[1]&x
            stats['weighted_larger_cases']+=1
        timing[n]=np.percentile(span,[50,95]).tolist()
    # Invisible defect beyond sparsity prior. Alter one state from the fitted unary function.
    novel=next(x for x in range(1,1<<N)if x not in queries)
    broken=lambda x: (x&1)^int(x==novel)
    guess=fit(N,queries,[(broken(x),) for x in queries])[0]
    assert guess is not None and guess(novel)!=broken(novel) and all(guess(x)==broken(x)for x in queries)
    counterfeit=inverse(N,[guess],[broken(novel)])
    assert counterfeit and (counterfeit[0]&~novel or counterfeit[1]&novel)
    assert inverse(1,[Local((0,),2)]*2,(0,1))is None
    assert inverse(1,[Local((0,),2)]*2,(0,1),1)==(0,0)
    assert inverse(1,[Local((0,),2)]*2,(None,None))==(0,0)
    assert inverse(1,[Local((0,),2)],(0,))==(0,1)
    result=dict(counts=stats,separation=lengths,large_ms_p50_p95=timing,
                missed_defect=dict(at=novel,predicted=guess(novel),actual=broken(novel),false_forced=counterfeit),
                design=sha(D/'design.json'),source=sha(D/'boundaries.py'),seconds=round(perf_counter()-start,3))
    print(result,flush=True)
    save(D/'boundaries.json',result)
if __name__=='__main__':
    assert __debug__
    verify()
