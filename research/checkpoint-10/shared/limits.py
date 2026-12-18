"""Information that a new question forces back into a representation."""
from joint import *
def rank(M):return np.linalg.matrix_rank(M)
def summary(tag,dev,test):
    labels,X=dev;query,Y=test;model=Basis(X);S=model.support
    n,d=S.shape
    # Fit a minimal linear view for physical outcomes, then add previously unseen questions.
    M=np.ones((n,1));sizes=[]
    for group in (S,questions(S,d),model.M):
        for v in group.T:
            new=np.c_[M,v]
            if rank(new)>M.shape[1]:M=new
        sizes.append(M.shape[1]-1)
    print(tag,'dimensions for marginals -> add goals -> universal',sizes,'dense rows',len(X),
        'groups',len(np.unique(labels)),'signature table bytes as uint8',S.size,
        'inverse entries',model.inv.size,'signature counts per group',n)
    assert np.allclose(M@np.linalg.solve(M,model.M),model.M)
    # Ability to recognize states outside the signature vocabulary needs retained support.
    # Erase each state in turn. Can its raw bits be mistaken for an old distribution?
    alias=0;negative=0
    for j in range(len(S)):
        subset=np.delete(S,j,0);b=Basis(subset)
        z=np.array([np.prod(S[j,list(ix)]) for ix in b.terms])
        p=z@b.inv
        alias+=int(np.min(p)>=0)
        negative+=int(np.min(p)<0)
    print('leave-one-pattern-out, apparent valid distribution',alias,'impossible distribution',negative)
    # Probe-acquisition example and independent source row identifiers.
    a,b,c,e,i,j,_,_=witness(S,5 if d==20 else 1)
    sample=[a,b,c,e];x=S[sample]
    for col in range(0,d,5 if d==20 else 1):
        m=[tuple(row[col:col+(5 if d==20 else 1)]) for row in x]
        assert sorted(m[:2])==sorted(m[2:])
    loc=[int(np.flatnonzero((X==row).all(1))[0]) for row in x]
    print('witness profiles',sample,'rows',loc,'bits',i,j,'pairs',x[:,[i,j]].tolist())
    for name,pair in [('same',x[:2]),('opposite',x[2:])]:
        z=model.counts(pair)
        both=model.answer(z,S[:,i]*S[:,j])
        either=model.answer(z,np.maximum(S[:,i],S[:,j]))
        print(name,'both',both,'either',either)
        assert np.isclose(both,np.mean(pair[:,i]*pair[:,j]))
    return S
def uncertainty():
    # Held-out code label clusters are owners, save clusters are the matched triples.
    rng=np.random.default_rng(108)
    for tag,dev,test in [('save',sample_groups('development'),sample_groups('heldout')),('code',*code())]:
        labels,X=dev;query,Y=test;d=X.shape[1]
        Q=questions(X,d)
        width=10 if d==5 else 4
        cost=0 if d==5 else np.array([0,.01,.03,.07])
        actual=questions(Y,d).reshape(len(Y),-1,width)-cost
        gains=np.zeros((len(Y),3))
        for g in np.unique(query):
            subset=labels==g
            scores=[Q[subset].mean(0),independent(X[subset].mean(0)),Q.mean(0)]
            idx=np.where(query==g)[0]
            for j,score in enumerate(scores):
                act=(score.round(12).reshape(-1,width)-cost).argmax(1)
                gains[idx,j]=actual[idx[:,None],np.arange(len(act)),act].mean(1)
        if tag=='save':clusters=gains.reshape(-1,3,3).mean(1)
        else:
            owner={i:g for i,d,g,h in json.load(open(D.parents[1]/'checkpoint-09/manifest.json'))}
            gr=defaultdict(list);index=0
            for i,r,m,*_ in map(json.loads,(D.parents[1]/'checkpoint-09/records.jsonl').read_text().splitlines()):
                if m!='old':continue
                g=owner[i]
                if int(hashlib.sha256(('shared/'+g).encode()).hexdigest(),16)%3:continue
                gr[g].append(gains[index:index+512].mean(0));index+=512
            assert index==len(gains)
            clusters=np.array([np.mean(v,0) for v in gr.values()])
        print(tag,'group-weighted utility',clusters.mean(0),'groups',len(clusters))
        for j in (1,2):
            diff=clusters[:,0]-clusters[:,j]
            print('joint minus',('independent' if j==1 else 'fixed'),'mean',round(diff.mean(),7),'paired range',np.quantile(rng.choice(diff,(5000,len(diff))).mean(1),[.025,.975]))
if __name__=='__main__':
    summary('save',sample_groups('development'),sample_groups('heldout'))
    summary('code',*code())
    uncertainty()
