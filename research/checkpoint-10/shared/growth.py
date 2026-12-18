"""Lazy exact test. Do not construct all interaction products or invert a universal basis."""
from joint import *
from sympy import Matrix,ones
def build(S):
    full=ones(len(S),1).row_join(Matrix(S.tolist()))
    pivots=list(full.rref()[1])
    return full[:,pivots]
def view(A,Q):
    # Choose independent rows to interpolate. Every other row is an independent check.
    idx=list(A.T.rref()[1]);assert len(idx)==A.cols
    weights=A[idx,:].inv()*Q[idx,:]
    return Q-A*weights,idx,weights
def learn(S,Q):
    M=build(S)
    residual,idx,weights=view(M,Q)
    pivots=list(residual.rref()[1])
    grown=M.row_join(residual[:,pivots])
    err,_,_=view(grown,Q)
    assert err.is_zero_matrix
    # Residual columns are new numerical distinctions, including signed contrasts.
    return M,grown,pivots
def run(tag,X):
    S=encode(X)
    Q=Matrix(questions(S,S.shape[1]).astype(int).tolist())
    M=build(S)
    residual,_,_=view(M,Q)
    # Choose one missing distinction at a time in the given order, count free transfer.
    known=sum(int(residual[:,j].is_zero_matrix) for j in range(Q.cols))
    A,B,p=learn(S,Q)
    print(tag,'original',M.cols-1,'requested',Q.cols,'already determined',known,'new dimensions',len(p),'others now determined',Q.cols-known-len(p),'final',B.cols-1)
    # Freeze all but one observed signature, fit a decoder, then challenge it.
    # A new row is never silently accepted as a known state.
    broken=expanded=wrong=total=0
    for i in range(len(S)):
        rest=[j for j in range(len(S)) if i!=j]
        full=ones(len(S),1).row_join(Matrix(S.tolist()))
        # Keep the SAME columns on the omitted row, including the basis extensions.
        all_features=full.row_join(Q)
        prior=all_features[rest,:]
        columns=list(prior.rref()[1])
        a=prior[:,columns]
        _,_,w=view(a,Q[rest,:])
        prediction=all_features[[i],columns]*w
        diff=sum(int(d!=0) for d in prediction-Q[i,:])
        wrong+=diff;total+=Q.cols
        broken+=int(diff>0)
        # Re-evaluate the independent-column condition after appending the observation.
        extend=list(all_features[:,columns].row_join(all_features).rref()[1])
        expanded+=int(len(extend)>len(columns))
    print(tag,'raw holdout violations without membership guard',broken,'of',len(S),'wrong query entries',wrong,'of',total,'expanded after observation',expanded)
    # Stronger novelty stress: intentionally hide every row where a pair co-occurs.
    # This can make a conjunction appear to be a constant.
    x=S[:,0];y=S[:,1];ix=np.flatnonzero(~((x==1)&(y==1)))
    if len(ix)<len(S):
        q=x*y
        assert np.all(q[ix]==0) and q.max()==1
        print(tag,'hidden co-occurrence: all observed targets zero, unseen ones',int(q.sum()))
if __name__=='__main__':
    run('save',sample_groups('development')[1])
    run('code',code()[0][1])
