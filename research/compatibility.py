"""Cross-version lookup experiment on PROJ2 traces. No package code executed."""
import os
for var in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:
    os.environ[var]='1'
from pathlib import Path
import collections, gzip, hashlib, json
import numpy as np
rng=np.random.default_rng(20261212)
folder=Path(__file__).resolve().parents[1]/'fork_az/guided/proj2/out'
# Compress the recorded outputs to integer IDs, retaining equality within columns.
rows=[]
packages=[]
tokens={}
for path in sorted(folder.glob('*/read.json.gz')):
    with gzip.open(path,'rt',encoding='utf8') as f:
        d=json.load(f)
    for r in d['rows']:
        vals=r.get('real') or []
        if len(vals)!=2486:continue
        rows.append(np.fromiter((tokens.setdefault(x,len(tokens)) for x in vals),dtype=np.int32,count=2486))
        packages.append(d['pkg'])
data=np.stack(rows)
assert len(rows)==5407
print('functions',len(rows),'packages',len(set(packages)))
def split(pkg):
    return int.from_bytes(hashlib.sha256(pkg.encode()).digest()[:4],'big')%5
fold=np.array(list(map(split,packages)))
# Each row represents a whole sequence. No package names or labels in the vectors.
groups=collections.defaultdict(list)
for i,row in enumerate(data):
    groups[row[:480].tobytes()].append(i)
ambiguous=[v for v in groups.values() if len(v)>1 and len({data[i].tobytes() for i in v})>1]
print('all ambiguous prefixes',len(ambiguous),'rows',sum(map(len,ambiguous)))
unique=np.array([v[0] for v in groups.values() if len(v)==1])
test=unique[fold[unique]==0]
train1=np.where((fold==1)|(fold==2))[0]
train2=np.where((fold==3)|(fold==4))[0]
anchor=rng.permutation(unique[fold[unique]!=0])
print('train A, train B, anchors available, test',len(train1),len(train2),len(anchor),len(test))
# Fixed random sketch of (input position, observed output), same seed for both windows.
# Every position contributes an independent signed coefficient times a random scalar for the output.
value=rng.standard_normal(len(tokens))
projection=rng.standard_normal((2486,128))
def sketch(width):
    return (value[data[:,:width]]@projection[:width])/np.sqrt(width)
def fit(X,ids):
    Z=X-X[ids].mean(axis=0)
    _,V=np.linalg.eigh(Z[ids].T@Z[ids])
    return Z@V[:,-32:]
def unit(x):
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-14)
def score(pred,goal):
    matches=np.argmax(unit(pred)@unit(goal).T,axis=1)==np.arange(len(pred))
    return int(matches.sum()),round(100*matches.mean(),2)
old=sketch(480)
A=fit(old,train1)
rotation=np.linalg.qr(rng.standard_normal((32,32)))[0]
for name,B in [('rotation',A@rotation),('refit',fit(old,train2)),('richer',fit(sketch(2486),train2))]:
    print(name,'raw',score(A[test],B[test]))
    for k in (64,256,1024):
        ids=anchor[:k]
        x,y=A[ids],B[ids]
        # Orthogonal alignment, linear map with offset, anchor-relative cosine profile.
        u,_,v=np.linalg.svd(x.T@y)
        M=np.linalg.lstsq(x-x.mean(0),y-y.mean(0),rcond=None)[0]
        pred=(A[test]-x.mean(0))@M+y.mean(0)
        print(k,'orthogonal',score(A[test]@u@v,B[test]),'affine',score(pred,B[test]),
            'relative',score(unit(A[test])@unit(x).T,unit(B[test])@unit(y).T))
    random_ids=rng.permutation(ids)
    wrong=np.linalg.lstsq(x-x.mean(0),B[random_ids]-y.mean(0),rcond=None)[0]
    # Follow-up after inspecting first run. Can we use this as a short list?
    similarities=unit(pred)@unit(B[test]).T
    ranks=1+np.sum(similarities>np.diag(similarities)[:,None],axis=1)
    assert np.all(np.sum(similarities==np.diag(similarities)[:,None],axis=1)==1)
    print('post hoc affine within 1, 5, 10, 50',*[int((ranks<=k).sum()) for k in (1,5,10,50)])
    # Keep the new PCA basis but withhold the extra observation window.
    if name=='richer':
        full=sketch(2486)
        center=full[train2].mean(0)
        Z=full[train2]-center
        _,V=np.linalg.eigh(Z.T@Z)
        partial=(old[test]*np.sqrt(480/2486)-center)@V[:,-32:]
        print('post hoc partial observations, new encoder',score(partial,B[test]))
    print('shuffled affine',score((A[test]-x.mean(0))@wrong+y.mean(0),B[test]))
    print('re-encode original',score(B[test],B[test]))
