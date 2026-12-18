"""Learn scoped expectation identities. Use held-back *summary queries* as the transfer target."""
from growth import *
from world import Sql,Local,run as original
from world_v2 import run as changed
import tempfile
def design(S):
    raw=ones(len(S),1).row_join(Matrix(S.tolist()))
    raw=raw.row_join(Matrix((S[:,0]*S[:,1]).tolist()))
    return raw
def solve(S):
    A=design(S);keep=list(A.rref()[1])
    y=Matrix((S[:,6]*S[:,7]).tolist())
    a=A[:,keep];res,_,w=view(a,y)
    pair=None
    if not res.is_zero_matrix:
        # New cross-action measurements may not mention the target action at all.
        for i,j in itertools.combinations(range(20),2):
            if i//5==j//5 or 1 in [i//5,j//5]:continue
            trial=a.row_join(Matrix((S[:,i]*S[:,j]).tolist()))
            if trial.rank()==a.cols:continue
            r,_,v=view(trial,y)
            if r.is_zero_matrix:pair=(i,j);w=v;break
        assert pair is not None
    nonzero=[(keep[j] if j<len(keep) else pair,str(v)) for j,v in enumerate(w) if v]
    print('chosen relationship',pair,'nonzero weights',nonzero)
    return dict(columns=keep,pair=pair,coefficients=list(map(int,w)),exact=all(int(v)==v for v in w))
def evaluate(model,Y):
    assert model['exact']
    a=np.c_[np.ones(len(Y),int),Y,Y[:,0]*Y[:,1]][:,model['columns']]
    if model['pair']:
        i,j=model['pair'];a=np.c_[a,Y[:,i]*Y[:,j]]
    return a@model['coefficients']
def main():
    S,T=[encode(data(s)[1].reshape(-1,20)) for s in ('development','v2-development')]
    m1=solve(S);m2=solve(T)
    assert m1['pair'] is None and m2['pair'] is not None
    (D/'models.json').write_text(json.dumps([m1,m2]))
    for tag in ['heldout','v2-heldout']:
        Y=data(tag)[1].reshape(-1,20).astype(int);actual=Y[:,6]*Y[:,7]
        print(tag,'original errors',sum(evaluate(m1,Y)!=actual),'revised errors',sum(evaluate(m2,Y)!=actual))
    # Enumerate every combination of decision-relevant scheduler knobs in the fixture.
    # Noise, replica delay and report flags do not enter storage actions.
    policies=list(itertools.product(('lost','committed','late_before','late_after'),range(3),(False,True),('none','before','after')))
    with tempfile.TemporaryDirectory(prefix='check-',dir=D) as tmp:
        store=Local(tmp)
        try:
            for version,fn,model in [('A',original,m1),('B',changed,m2),('A again',original,m1)]:
                series=[]
                for idx,(phase,others,same,later) in enumerate(policies):
                    r=fn(store,idx,[phase,others,same,0,0,0,later])
                    series.append([a for a,b in r['branches']])
                Y=np.array(series).reshape(-1,20)
                print(version,'schedules',len(Y),'patterns',len(encode(Y)),'misses',sum(evaluate(model,Y)!=Y[:,6]*Y[:,7]))
                np.testing.assert_array_equal(evaluate(model,Y),Y[:,6]*Y[:,7])
        finally:store.close()
if __name__=='__main__':main()
