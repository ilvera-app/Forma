"""Paired, degree-preserving intervention test. Run after collect.py."""
import os
for v in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[v]='1'
from pathlib import Path
import numpy as np,json,hashlib,collections
from sklearn.ensemble import ExtraTreesClassifier
from sklearn.model_selection import GroupKFold
D=Path(__file__).resolve().parent
def read():
    return [json.loads(l) for l in (D/'observations.jsonl').read_text(encoding='utf8').splitlines()]
def groups(rows):
    parent={}
    def root(x):
        k=parent.setdefault(x,x)
        if k!=x:parent[x]=root(k)
        return parent[x]
    def merge(a,b):
        x,y=root(a),root(b)
        if x!=y:parent[max(x,y)]=min(x,y)
    for r in rows:
        p=r['pkg']
        merge(p,'key:'+r['key'])
        if p.startswith('@'):merge(p,p.split('/')[0])
    return np.array([root(r['pkg']) for r in rows])
def describe(v):
    return [float(v[0]==s) for s in 'snubN']+[np.log1p(len(v)-1),float(v in ('s','n0','bfalse','uundefined','N','nNaN'))]
def features(u,y,a):
    return describe(u)+describe(y)+describe(a)+[float(a==u),float(a==y),float(u==y),float(a[:1]==u[:1]),float(a[:1]==y[:1]),float(len(a)==len(u)),float(len(a)==len(y))]
def build(rows):
    rng=np.random.default_rng(576)
    F=[];Y=[];sid=[];step=[];loc=[]
    for s,r in enumerate(rows):
        for j,(i,u,y,a,b,ya,yb) in enumerate(r['pairs']):
            if rng.integers(2):a,b,ya,yb=b,a,yb,ya
            assert a!=b
            F.append([features(u,y,a),features(u,y,b)])
            Y.append([ya!=y,yb!=y])
            sid.append(s);step.append(j);loc.append(i)
    return np.array(F),np.array(Y,int),np.array(sid),np.array(step),np.array(loc)
def model(x,y,xt):
    est=ExtraTreesClassifier(n_estimators=60,min_samples_leaf=12,n_jobs=1,random_state=151,max_features=0.7)
    est.fit(x.reshape(-1,x.shape[-1]),y.ravel())
    return est.predict_proba(xt.reshape(-1,xt.shape[-1]))[:,1].reshape(xt.shape[:2])
def infer(p,observed):
    # Compare predicted and observed changes on earlier interventions. A tie means no route evidence.
    d=((p-observed[:,None])**2).sum(0)
    return np.array([.5,.5]) if abs(d[0]-d[1])<1e-10 else np.eye(2)[d.argmin()]
def run():
    rows=read();group=groups(rows)
    X,Y,S,J,L=build(rows)
    print('sites, distinct functions, packages, families, biggest family sites',len(rows),len({r['id'] for r in rows}),len({r['pkg'] for r in rows}),len(set(group)),max(collections.Counter(group).values()))
    print('inputs checked',len(X),'test pairs',sum(J>=8))
    P=np.zeros_like(Y,float);flat=P.copy();blind=P.copy()
    for tr,te in GroupKFold(n_splits=5).split(X,Y,group[S]):
        assert set(group[S[tr]]).isdisjoint(group[S[te]])
        assert not {rows[s]['key'] for s in np.unique(S[te])}.intersection(rows[s]['key'] for s in np.unique(S[tr]))
        print('fold train/test pairs',len(tr),len(te),flush=True)
        P[te]=model(X[tr],Y[tr],X[te])
        both=np.tile(X.reshape(len(X),1,-1),(1,2,1))
        sel=np.tile(np.array([0.,1.])[None,:,None],(len(X),1,1))
        withwire=np.concatenate([both,sel],axis=2)
        flat[te]=model(withwire[tr],Y[tr],withwire[te])
        blind[te]=model(both[tr],Y[tr],both[te])
    assert np.allclose(blind[:,0],blind[:,1])
    preds={'count-only':np.full(P.shape,.5),'flat blind':blind,'blind mean':P.mean(1,keepdims=True).repeat(2,axis=1),
           'exact wire':P,'flat + wire':flat,'wrong wire':P[:,::-1],
           'change spreads':1-X[:,:,21],'replay definition':Y}
    # Each world uses a fixed but unlabelled channel over earlier probes. No labels from evaluated rows.
    for k in (1,4,8):
        result=np.zeros_like(P)
        success=[]
        for s in range(len(rows)):
            past=(S==s)&(J<k);future=(S==s)&(J>=8)
            assert not set(L[past]).intersection(L[future])
            for wire in (0,1):
                w=infer(P[past],Y[past,wire])
                result[future,wire]=P[future]@w
                success.append(w[wire])
        print('calibration',k,'route correct with half credit ties',np.mean(success),'undecided',np.mean(np.array(success)==.5))
        preds['infer '+str(k)]=result
    test=J>=8
    changed=(1-X[:,:,21]).astype(bool)
    print('changed helper events / caller output unchanged',changed[test].sum(),(changed[test]&(Y[test]==0)).sum())
    varying=Y[:,0]!=Y[:,1]
    hard=changed.all(1)
    print('route matters',sum(test&varying),'both altered',sum(test&hard),'both altered and route matters',sum(test&hard&varying))
    def scores(mask):
        print('method | brier | accuracy, .5 ties half credit | family mean brier')
        if not mask.any():return
        idx=np.unique(group[S[mask]],return_inverse=True)[1].ravel()
        avg={}
        for name,p in preds.items():
            error=((p[mask]-Y[mask])**2).mean(1)
            acc=np.where(p[mask]==.5,.5,(p[mask]>.5)==Y[mask]).mean()
            avg[name]=np.bincount(idx,weights=error)/np.bincount(idx)
            print(name,*np.round([error.mean(),acc,avg[name].mean()],5))
        sample=np.random.default_rng(4).integers(len(avg[name]),size=(5000,len(avg[name])))
        for a,b in [('blind mean','exact wire'),('blind mean','infer 8'),('change spreads','exact wire'),('flat + wire','exact wire')]:
            diff=avg[a]-avg[b]
            print(a,'minus',b,'family interval',np.round(np.quantile(diff[sample].mean(1),[.025,.975]),5))
    for label,mask in [('ALL',test),('DIFFERENT EFFECT',test&varying),('BOTH ALTERED',test&hard)]:
        print(label);scores(mask)
    for title,mask in [('route matters',test&varying),('masked',test&hard&(Y.sum(1)==0)),('nontrivial',test&hard&varying)]:
        print(title)
        for q in np.flatnonzero(mask)[:2]:
            r=rows[S[q]]
            print(r['pkg'],r['name'],r['id'],r['site'],ascii(r['pairs'][J[q]])[:360])
if __name__=='__main__':run()
