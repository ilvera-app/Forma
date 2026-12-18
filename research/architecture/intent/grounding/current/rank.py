"""Rank before grading. No Multilingual solution fields are read here."""
from source import *
from forward import paths as changed_paths
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits

def check_freeze():
    assert __debug__
    for line in (D/'frozen.txt').read_text(encoding='utf-8-sig').splitlines():
        name,sha=line.split()
        assert digest((D/name).read_bytes())==sha.lower()

def verified_truth():
    db=reader()
    gold={key:set(changed_paths(diff)) for key,diff in db.execute('select instance_id,patch from verified').fetchall()}
    db.close()
    assert len(gold)==500 and all(gold.values())
    return gold

def read_index(key):
    with np.load(cache/(key+'.npz'),allow_pickle=False) as f:
        return f['features'],f['paths'].tolist(),f['oids'].tolist(),f['base'].item()

def order(scores):
    return np.argsort(-scores,kind='stable')

def normalize(x):
    return np.stack((x,x/(x.max(axis=0)+1e-8)),axis=-1).reshape(len(x),-1)

def examples(items,gold):
    result=[]
    rng=np.random.default_rng(4417)
    for repo,key,commit,_,_ in items:
        x,names,_,sha=read_index(key)
        assert sha==commit
        y=np.array([name in gold[key] for name in names])
        if not y.any():continue
        samples=np.unique(np.concatenate([np.flatnonzero(y),order(x[:,17])[:15],order(x[:,0])[:8],
                      order(x[:,23])[:8],rng.choice(len(names),min(10,len(names)),replace=False)]))
        labels=y[samples]
        weights=np.where(labels,1/labels.sum(),1/max(1,(~labels).sum()))
        result.append((repo,normalize(x)[samples],labels,weights))
    return result

def fit(rows,exclude):
    selected=[(x,y,w) for repo,x,y,w in rows if repo!=exclude]
    x,y,w=zip(*selected)
    x=np.vstack(x);y=np.concatenate(y);w=np.concatenate(w)
    clfs={}
    for name,cols in [('source',29),('recent',34),('extended',37)]:
        if exclude is None and name=='extended':continue
        clf=HistGradientBoostingClassifier(max_iter=55,max_leaf_nodes=12,max_bins=63,min_samples_leaf=18,
            learning_rate=.13,early_stopping=False,random_state=4417,l2_regularization=.3)
        clfs[name]=clf.fit(x[:,:cols*2],y,sample_weight=w)
    return clfs

def predict(raw,clfs):
    x=normalize(raw)
    scores=dict(path=raw[:,0],bm25=raw[:,17],history=raw[:,32])
    for name,clf in clfs.items():
        scores[name]=clf.decision_function(x[:,:clf.n_features_in_])
    rotated=x[:,:68].copy()
    rotated[:,58:]=np.roll(rotated[:,58:],max(1,len(x)//2),axis=0)
    scores['wrong_history']=clfs['recent'].decision_function(rotated)
    return scores

def proposal(row,clfs):
    repo,key,commit,q,_=row
    start=time.perf_counter()
    x,names,oids,sha=read_index(key)
    assert sha==commit
    predictions={}
    for name,s in predict(x,clfs).items():
        ids=order(s)[:10]
        # All-zero history, path or source evidence cannot recommend a file.
        if name in ('path','history','bm25'):ids=ids[s[ids]>0]
        predictions[name]=[[names[j],oids[j],float(s[j])] for j in ids]
    return dict(id=key,repo=repo,commit=commit,count=len(names),predictions=predictions,
                ms=1000*(time.perf_counter()-start),permission=None)

def run():
    check_freeze()
    start=time.perf_counter()
    base=requests();external=fresh()
    repos=sorted(set(r[0] for r in base))
    assert set(r[0] for r in external).isdisjoint(repos)
    assert len(external)==202 and len(set(r[0] for r in external))==18
    all_examples=examples(base,verified_truth())
    print('training examples',len(all_examples),flush=True)
    records=[]
    for excluded in [None]+repos:
        subset=external if excluded is None else [r for r in base if r[0]==excluded]
        clfs=fit(all_examples,excluded)
        for row in subset:records.append(proposal(row,clfs))
        print(excluded or 'external',len(subset),round(time.perf_counter()-start,1),flush=True)
    assert len(records)==len(set(r['id'] for r in records))==702
    target=D/'predictions.json'
    target.write_text(json.dumps(records))
    meta=dict(sha=digest(target.read_bytes()),training=len(all_examples),seconds=time.perf_counter()-start,
              peak_mib=psutil.Process().memory_info().peak_wset/2**20)
    (D/'lock.json').write_text(json.dumps(meta,indent=2))
    print(meta,flush=True)

if __name__=='__main__':
    with threadpool_limits(limits=2):run()
