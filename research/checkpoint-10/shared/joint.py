"""Learn coordinates for questions that were not given when experience was recorded."""
from decide import *
from math import comb
from fractions import Fraction
from pathlib import Path
import sys,collections
def encode(X):
    return np.unique(X.astype(np.int8),axis=0)
class Basis:
    def __init__(self,x):
        self.support=S=encode(x);size=len(S)
        self.terms=[];M=np.empty((size,0))
        for degree in range(S.shape[1]+1):
            for ix in itertools.combinations(range(S.shape[1]),degree):
                y=S[:,ix].prod(1).astype(float)
                trial=np.column_stack([M,y])
                if np.linalg.matrix_rank(trial)>M.shape[1]:
                    self.terms.append(ix);M=trial
                if len(self.terms)==size:break
            if len(self.terms)==size:break
        self.M=M
        self.inv=np.linalg.inv(M)
        # Exact left/right inverse check in integer arithmetic whenever possible.
        assert np.allclose(self.inv,self.inv.round())
        A=M.astype('int64');B=self.inv.round().astype('int64')
        assert np.array_equal(A@B,np.eye(size)) and np.array_equal(B@A,np.eye(size))
        self.known={tuple(row):j for j,row in enumerate(S)}
    def counts(self,x):
        ix=np.array([self.known[tuple(row)] for row in x])
        return self.M[ix].sum(0)
    def answer(self,counts,questions):
        return counts@self.inv@questions/counts[0]
    def report(self,x):
        seen=sum(tuple(v) in self.known for v in x)
        print('bits, signatures, degree counts',self.support.shape[1],len(self.support),Counter(map(len,self.terms)))
        print('supported rows',seen,len(x),'previously unseen patterns',len(set(map(tuple,x))-self.known.keys()))
        print('terms',self.terms)
def witness(S,block):
    # With block > 1, match even the full outcome distribution per individual action.
    pairs=defaultdict(list)
    for i,j in itertools.combinations_with_replacement(range(len(S)),2):
        s,t=S[i],S[j]
        key=tuple(tuple(sorted((tuple(s[k:k+block]),tuple(t[k:k+block])))) for k in range(0,len(s),block))
        for a,b in pairs[key]:
            for u,v in itertools.combinations(range(len(s)),2):
                lo=S[a,u]*S[a,v]+S[b,u]*S[b,v]
                hi=s[u]*s[v]+t[u]*t[v]
                if lo!=hi:return [a,b,i,j,u,v,int(lo),int(hi)]
        pairs[key].append((i,j))
    return None
def sample_groups(tag):
    x,y=data(tag);tree=json.loads((D/'views.json').read_text())['shared']
    return np.array([read(tree,row)[0][0] for row in x]),y.reshape(len(x),-1)
def questions(S,dim):
    if dim==5:
        return np.stack([np.logical_or(S[:,a],S[:,b]) for a,b in itertools.combinations(range(5),2)],1).astype(float)
    y=S.reshape(-1,4,5)
    return np.stack([((y[:,:,i]==u)&(y[:,:,j]==v)).astype(float) for i,j in itertools.combinations(range(5),2) for u,v in itertools.product((0,1),repeat=2)],1).reshape(len(y),-1)
def independent(p):
    if len(p)==5:return np.array([1-(1-p[a])*(1-p[b]) for a,b in itertools.combinations(range(5),2)])
    y=p.reshape(4,5)
    return np.array([(y[:,i] if u else 1-y[:,i])*(y[:,j] if v else 1-y[:,j]) for i,j in itertools.combinations(range(5),2) for u,v in itertools.product((0,1),repeat=2)]).reshape(-1)
def trial(tag,dev,test):
    labels,X=dev;query,Y=test;dim=X.shape[1]
    model=Basis(X);model.report(Y)
    answer=questions(model.support,dim)
    print('signature witness',witness(model.support,1),'full action witness',witness(model.support,5 if dim==20 else 1))
    slug={'support':model.support.tolist(),'basis':model.terms,'inverse':model.inv.round().astype(int).tolist()}
    (D/(tag+'-basis.json')).write_text(json.dumps(slug,indent=2))
    predictions=defaultdict(list);cases=[]
    unconditional=questions(X,dim).mean(0)
    for g in np.unique(query):
        ids=np.flatnonzero(labels==g);ids=ids if len(ids) else np.arange(len(X))
        w=X[ids];z=model.counts(w);estimate=model.answer(z,answer)
        histogram=np.bincount([model.known[tuple(row)] for row in w],minlength=len(model.support))
        exact=histogram@answer/len(w);direct=questions(w,dim).mean(0)
        np.testing.assert_allclose(estimate,exact,atol=1e-12)
        np.testing.assert_allclose(estimate,direct,atol=1e-12)
        target=questions(Y[query==g],dim);cases.append(target)
        for k,vector in [('joint',estimate),('independent',independent(w.mean(0))),('unconditional',unconditional)]:
            predictions[k].append(np.broadcast_to(vector,target.shape))
    target=np.vstack(cases);cost=0. if dim==5 else np.array([0,.01,.03,.07])
    width=10 if dim==5 else 4
    actual=target.reshape(len(target),-1,width)-cost
    print(tag,'forecast rows',len(target),'questions',actual.shape[1],'actions',width)
    for k,v in predictions.items():
        p=np.vstack(v);action=(np.round(p.reshape(actual.shape),12)-cost).argmax(2)
        reward=np.take_along_axis(actual,action[:,:,None],axis=2)[:,:,0]
        print(k,'Brier',round(np.mean((p-target)**2),7),'realized utility',round(reward.mean(),7),'choices',Counter(action.ravel().tolist()))
def code():
    root=D.parents[1]/'checkpoint-09'
    sys.path.insert(0,str(root))
    from harness import inputs
    from bench import rows,oracle
    templates=list(rows('templates.jsonl'));grid={d:inputs(d)[-1] for d in range(2,7)}
    with (root/'forecasts.bin').open('rb') as f:
        keep=defaultdict(dict)
        for i,r,m,*_ in map(json.loads,(root/'records.jsonl').read_text().splitlines()):
            p=np.frombuffer(f.read(4096),dtype='<f4').reshape(2,512)[1]
            if m!='chain_replay':keep[i,r][m]=p>=.5
    split=defaultdict(list);groups=defaultdict(set)
    for (i,r),methods in keep.items():
        repo,_,_,d,e=templates[i]
        owner=repo.split('/')[0].lower()
        test=int(hashlib.sha256(('shared/'+owner).encode()).hexdigest(),16)%3==0
        y=oracle(e,grid[d])
        X=np.array([methods[k]==y for k in ('old','bigfixed','bigblind','guided','fuse')]).T
        split[test].append(np.c_[np.full(len(y),d),X]);groups[test].add(owner)
    assert not groups[0]&groups[1]
    print('owner split',len(groups[0]),len(groups[1]))
    return [(v[:,0],v[:,1:]) for v in map(lambda k:np.vstack(split[k]),[False,True])]
if __name__=='__main__':
    trial('save',sample_groups('development'),sample_groups('heldout'))
    trial('code',*code())


