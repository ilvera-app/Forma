"""One relation found on V1, then challenged with a change to the actual adapter logic."""
from growth import *
def verify():
    sets=[data(s)[1].reshape(-1,20).astype(int) for s in ('development','heldout','v2-development','v2-heldout')]
    A,B,C,D=sets
    S=encode(A);T=encode(C);U=encode(np.vstack((S,T)))
    full=ones(len(S),1).row_join(Matrix(S.tolist()))
    cols=list(full.rref()[1])
    q=lambda x:Matrix(questions(x,20).astype(int).tolist())
    # Index 12: wait, recorded AND visible. 77: resend, visible AND duplicate.
    def raw(x):return ones(len(x),1).row_join(Matrix(x.tolist()))[:,cols].row_join(q(x)[:,12])
    assert not view(build(S),q(S)[:,77])[0].is_zero_matrix
    assert not view(build(S),q(S)[:,12])[0].is_zero_matrix
    R,_,W=view(raw(S),q(S)[:,77])
    assert R.is_zero_matrix
    print('V1 columns',cols,'decoder',W.T)
    for n,x in enumerate(sets):
        a=np.c_[np.ones(len(x)),x][:,cols]
        z=np.c_[a,x[:,0]*x[:,1]]
        miss=np.flatnonzero(z@np.array(W,dtype=int).ravel()!=x[:,6]*x[:,7])
        unseen=sum(tuple(row) not in set(map(tuple,S)) for row in x)
        print('set',n,'rows',len(x),'unseen',unseen,'wrong if stale',len(miss),'first miss',list(miss[:1]))
    for j in range(4):
        Q=q(S);base=build(S);R=view(base,Q)[0]
        _,larger,_=learn(S,Q[:,[k for k in range(Q.cols) if k%4!=j]])
        later=view(larger,Q)[0]
        def unresolved(v):return sum(not v[:,i].is_zero_matrix for i in range(j,160,4))
        print('withheld action',j,'unresolved before, after',unresolved(R),unresolved(later))
    print('supports',len(S),len(T),len(U))
    # Keep prior coordinates while exposing new dependencies. If the V1 coordinate
    # subset has become lossy, recover the original first-order readings first.
    for name,Q in [('V2',T),('both',U)]:
        endpoint=q(Q)[:,77];source=q(Q)[:,12]
        candidate=build(Q).row_join(source)
        before=candidate.rank()
        A=candidate[:,list(candidate.rref()[1])]
        gap,_,w=view(A,endpoint)
        print(name,'target in prior view plus source?',gap.is_zero_matrix,'ranks',before,A.row_join(endpoint).rank())
        if not gap.is_zero_matrix:
            # Search for a different conjunction yielding the needed information.
            for k in range(160):
                if k//16==4:continue
                V=A.row_join(q(Q)[:,k])
                if V.rank()>A.cols and V.row_join(endpoint).rank()==V.cols:
                    print('alternative extra question',k);break
        else:print(name,'decoder',w.T)
    # Frozen V2 decoding, validation on independently run V2 episodes.
    v2=build(T);source=q(T)[:,12]
    raw2=v2.row_join(source);keep=list(raw2.rref()[1]);raw2=raw2[:,keep]
    gap,_,w=view(raw2,q(T)[:,77])
    if not gap.is_zero_matrix:
        print('requires another distinction before reuse');return
    mapping={tuple(row):j for j,row in enumerate(T)}
    n=unknown=0
    for row in D:
        i=mapping.get(tuple(row))
        if i is None:unknown+=1;continue
        n+=int((raw2[i,:]*w)[0]!=int(row[6]*row[7]))
    print('V2 wrong after revision',n,'unresolved',unknown)
    assert (raw(S)*W-q(S)[:,77]).is_zero_matrix
if __name__=='__main__':verify()
