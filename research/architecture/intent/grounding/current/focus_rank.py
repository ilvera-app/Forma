from focus import *
from sklearn.ensemble import ExtraTreesClassifier
def features(key):
    with np.load(focusdir/(key+'.npz'),allow_pickle=False) as f:
        ids=f['ids']
        features=np.hstack([f['core'][:,:58],f['extra'],f['core'][:,58:68]])
    return ids,features

def train_data(base):
    gold=verified_truth()
    train=[]
    for r,key,sha,_,_ in base:
        ids,x=features(key)
        paths=load_case(key)[1]
        y=np.array([paths[i] in gold[key] for i in ids])
        if not y.any() or y.all():continue
        train.append((r,x,y,np.where(y,1/y.sum(),1/(~y).sum())))
    return train

def train_fold(train,repo,ex):
    subset=[(x,y,w) for r,x,y,w in train if r!=repo]
    xs,ys,weights=zip(*subset)
    x=np.vstack(xs);y=np.concatenate(ys);weight=np.concatenate(weights)
    results=[dict(id=k,project=r,commit=c,ranks={},permission=None) for r,k,c,_,_ in ex]
    short=[features(k) for _,k,_,_,_ in ex]
    n=np.cumsum([len(ids) for ids,_ in short])
    test=np.vstack([z for _,z in short])
    for key,cut in [('same_list',58),('passage',x.shape[1]-10),('passage_recent',x.shape[1])]:
        net=ExtraTreesClassifier(n_estimators=96,max_depth=20,min_samples_leaf=2,max_features='sqrt',
              random_state=4417,n_jobs=2)
        net.fit(x[:,:cut],y,sample_weight=weight)
        scores=np.split(net.predict_proba(test[:,:cut])[:,1],n[:-1])
        for r,(ids,_),s in zip(results,short,scores,strict=True):
            r['ranks'][key]=[int(i) for i in ids[order(s)[:10]]]
    return results

def run_folds():
    check_freeze()
    for line in (D/'focus.sha256').read_text(encoding='utf-8-sig').splitlines():
        name,sha=line.split()
        assert digest((D/name).read_bytes())==sha.lower()
    start=time.perf_counter()
    base=requests()
    train=train_data(base)
    output=[]
    for excluded in sorted(set(r[0] for r in base))+[None]:
        rows=[r for r in base if r[0]==excluded] if excluded else fresh()+holdout()
        results=train_fold(train,excluded,rows)
        output+=results
        print('fold',excluded,len(rows),round(time.perf_counter()-start,1),flush=True)
    net=fit(examples(base,verified_truth()),None)
    prior={r['id']:r for r in json.loads((D/'predictions.json').read_text())}
    for r in output:
        key=r['id']
        raw,names,oids,sha=load_case(key)
        if key in prior:
            positions={v:i for i,v in enumerate(names)}
            for k in ('bm25','source','recent'):
                r['ranks'][k]=[positions[p] for p,_,_ in prior[key]['predictions'][k]]
        else:
            for k,s in predict(raw,net).items():
                if k in ('bm25','source','recent'):
                    r['ranks'][k]=[int(i) for i in order(s)[:10] if k!='bm25' or s[i]>0]
    assert len({r['id'] for r in output})==800
    target=D/'focus-predictions.json'
    target.write_text(json.dumps(output))
    (D/'focus-lock.json').write_text(json.dumps(dict(sha=digest(target.read_bytes()),training=len(train),
          elapsed=time.perf_counter()-start,peak=psutil.Process().memory_info().peak_wset/2**20)))

if __name__=='__main__':
    with threadpool_limits(limits=2):run_folds()
