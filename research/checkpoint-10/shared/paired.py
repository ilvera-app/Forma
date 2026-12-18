"""Paired intervention and version-blind transfer on the pooled support."""
from repair import D, Local, original, changed, data, encode, evaluate, solve
import numpy as np
import itertools, json, tempfile

def main():
    models = json.loads((D/'models.json').read_text())
    S = encode(np.vstack([data(tag)[1].reshape(-1,20)
                          for tag in ('development','v2-development')]))
    pooled = solve(S)
    for tag in ('heldout','v2-heldout'):
        X=data(tag)[1].reshape(-1,20).astype(int)
        np.testing.assert_array_equal(evaluate(pooled,X),X[:,6]*X[:,7])
        print(tag,len(X),'pooled misses 0')
    knobs = list(itertools.product(('lost','committed','late_before','late_after'),
                                   range(3),(False,True),('none','before','after')))
    with tempfile.TemporaryDirectory(prefix='paired-',dir=D) as tmp:
        store=Local(tmp)
        try:
            def replay(fn):
                rows=[]
                for idx,(phase,others,same,later) in enumerate(knobs):
                    record=fn(store,idx,[phase,others,same,0,0,0,later])
                    rows.append([a for a,b in record['branches']])
                return np.array(rows,dtype=int).reshape(-1,20)
            a,b,c = map(replay,(original,changed,original))
        finally:store.close()
    np.testing.assert_array_equal(a,c)
    np.testing.assert_array_equal(a[:,:15],b[:,:15])
    print('A-B-A identical on return, changes only in dedup',np.any(a!=b,axis=1).sum())
    for name,X in [('A',a),('B',b)]:
        target=X[:,6]*X[:,7]
        np.testing.assert_array_equal(evaluate(pooled,X),target)
        errs = [evaluate(m,X)!=target for m in models]
        print(name,'A errors, B errors, pooled errors',*[int(e.sum()) for e in errs],0)
        idx=np.flatnonzero(errs[0]|errs[1])[0]
        print('example',knobs[idx],X[idx].reshape(4,5).tolist(), 'actual',target[idx])
if __name__=='__main__':main()
