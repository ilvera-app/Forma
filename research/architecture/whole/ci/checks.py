"""Counterexamples to accidental outcome lookahead and bad ordering arithmetic."""
from views import *
from evaluation import check,cuts,targets
import itertools

def visibility(project):
    jobs,tests,o,r,y=reserve(project)
    a=START+WIDTH
    b=min(a+WIDTH,len(jobs))
    assert b>a
    kept=np.unique(r[:o[b]])
    l=[tests[i] for i in kept]
    k=np.searchsorted(kept,r[:o[b]]).astype('i')
    prefix=y[:o[a-GAP]].copy()
    old=link_matrices(jobs[:b],l)
    values,keys,valid=block(a,b,jobs[:b],o[:b+1],k,prefix,old,len(l))
    prior=np.load(VIEWS/project/(str(a)+'.npy'),allow_pickle=False)
    assert np.allclose(values,prior,atol=2.e-6,rtol=1.e-6)
    assert all(not set(jobs[j]['commits'])&set(jobs[i]['commits']) for j in range(a,b) for i in valid)
    try:block(a,b,jobs[:b],o[:b+1],k,y[:o[b]],old,len(l))
    except ValueError:pass
    else:raise AssertionError('unsafe history window')
    # A different orientation of the class directory must not change scores.
    rev=l[::-1]
    r2=len(l)-1-k
    m,keys2,_=block(a,b,jobs[:b],o[:b+1],r2,prefix,link_matrices(jobs[:b],rev),len(l))
    assert keys==keys2 and np.allclose(values,m,atol=2.e-6,rtol=1.e-6)
    # Exposure to real historical outcomes must have an effect.
    changed,_,_=block(a,b,jobs[:b],o[:b+1],k,1-prefix,old,len(l))
    assert np.any(changed!=values)
    cold,_=np.nonzero(np.isfinite(values[:1]))
    pairs=cuts(*targets(project))
    assert np.all(pairs[2]%2==0)
    return dict(project=project,at=a,rows=len(m),tests=len(l),differences=int((np.abs(values-m)>2e-6).sum()),
            pair_events=len(pairs[0]),max_abs=float(np.max(np.abs(values-m))))

if __name__=='__main__':
    check()
    results=[visibility(p) for p in load(D/'bundles.json')['fit'][:6]]
    put(D/'checks.json',results)
    print(results)
