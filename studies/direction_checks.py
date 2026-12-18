"""Exhaustive independent reference for small tables and their rank defects."""
from __future__ import annotations

from collections import Counter
import itertools,math,random,sys,time

from forma.quantities import spans,solve,emit,available,propose
from forma.imagine import Situation
from forma.concepts import Term,arg,literal,same,execute
from forma.paths import require,sha,seal,key,STATE,HOME,read,component_name

def test(label):
    import numpy as np
    # Small integers and independent rational linear solve via exact determinants.
    # Require a nonzero full-rank minor, integral coefficients and exact residual.
    def det(mat):
        if len(mat)==1:return mat[0][0]
        return sum((-1)**i*x*det([v[:i]+v[i+1:]for v in mat[1:]])for i,x in enumerate(mat[0]))
    def solution(columns,y):
        a=[(*t,1)for t in zip(*columns,strict=True)]
        n=len(columns)+1
        for indices in itertools.combinations(range(len(a)),n):
            table=[a[i]for i in indices]
            d=det(table)
            if not d:continue
            u=[det([a[i][:j]+(y[i],)+a[i][j+1:]for i in indices])for j in range(n)]
            if not all(u[:-1])or any(x%d for x in u):return None
            b=tuple(x//d for x in u)
            if max(abs(x).bit_length()for x in b)>16:return None
            if all(sum(x*v for x,v in zip(row,b,strict=True))==z for row,z in zip(a,y,strict=True)):return b
            return None
        return None
    rng=random.Random(653194)
    totals=Counter()
    evidence=[]
    start=time.monotonic()
    for trial in range(160):
        width=2 if trial<100 else 3
        n=6 if width==2 else 7
        cols=[[rng.randint(-8,8)for j in range(n)]for _ in range(5)]
        ext=[0]*n if trial%3==0 else [t*(-3)+5 for t in cols[0]]if trial%3==1 else list(cols[1])
        cols.append(ext)
        count=trial%width+1
        ids=tuple(rng.sample(range(5),count))
        coeff=[rng.choice([-15,-2,7,9])for _ in ids]
        y=[sum(cols[j][i]*b for j,b in zip(ids,coeff))+11 for i in range(n)]
        if trial%4==0:y[-1]+=1
        if trial%11==0:
            for col in cols:col[-1]=col[0]
            y[-1]=y[0]+1
        if trial%13==0:y=[4]*n
        best={}
        candidate={}
        for size in range(1,width+1):
            for ix in itertools.combinations(range(len(cols)),size):
                totals["subsets"]+=1
                values=solution([cols[i]for i in ix],y)
                if values:best[ix]=values
        meter=Counter()
        for ix in spans(cols,y,width=width,meter=meter):
            totals["proposed"]+=1
            values=solve([cols[i]for i in ix],y)
            if values:candidate[ix]=values
        require(best==candidate,f"Search differs on {trial}: {best} {candidate}")
        for ix,v in candidate.items():
            terms=[arg(i)for i in ix]
            expression=emit(terms,v)
            actual=execute(Term.read(expression.code),list(zip(*cols,strict=True)))
            require(key(actual)==key(y),"Different actual result")
        assert meter["projections"]<=len(cols)*(len(cols)+1)
        totals.update(meter)
        totals[f"rank {width} trials"]+=1
        totals["verified"]+=len(best)
        evidence.append(key([cols,y,list(best.items())]))
    # No automatic numerical proposal should be eligible on any of these.
    for values in [
        [([i],i)for i in range(4)], [([i%2],i%2)for i in range(36)],
        [([i],False)for i in range(10)], [([i],str(i))for i in range(10)],
        [([i],i%2)for i in range(10)], [([i],float(i))for i in range(10)],
    ]:
        q=Situation(values)
        require(not available(q)and not propose(q)[0],"Unsupported proposal escaped")
        totals["held"]+=1
    print(totals)
    print(seal(HOME/"results/quantities"/component_name(label)/"audit.json",dict(totals=totals,duration=time.monotonic()-start,
             script=sha(__file__),runtime=sha(HOME/"forma/quantities.py"),checks=evidence)))


if __name__=="__main__":test(sys.argv[1])
