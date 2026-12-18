"""Frozen evaluation. Printed predictions contain public IDs only."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='2'
from data import *
from compare import *
import time
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits

def array(x,keys):
    m=np.concatenate([x[k] for k in keys],2)
    return m.reshape(-1,m.shape[2])

def model(banks,keys,exclude=None,shuffle=False):
    rng=np.random.default_rng(SEED)
    X=[];y=[];w=[]
    for repo,x in banks.items():
        if repo==exclude:continue
        n=len(x['code'])
        X.append(array(x,keys))
        truth=np.arange(n)
        if shuffle:rng.shuffle(truth)
        lab=(truth[:,None]==np.arange(n)[None,:]).ravel()
        y.append(lab)
        w.append(np.where(lab,1.,1./(n-1)))
    clf=HistGradientBoostingClassifier(max_iter=45,max_leaf_nodes=12,max_bins=63,min_samples_leaf=18,
        learning_rate=.13,early_stopping=False,random_state=SEED,l2_regularization=.3)
    return clf.fit(np.vstack(X),np.concatenate(y),sample_weight=np.concatenate(w))

def predict(clf,x,keys):
    return clf.decision_function(array(x,keys)).reshape(x[keys[0]].shape[:2])

def ranks(s):
    # Independent tie order. No row-order advantage for the known associations.
    n=s.shape[1]
    perm=np.random.default_rng(SEED+n).permutation(n)
    return perm[np.argsort(-s[:,perm],axis=1,kind='stable')]

def joined(bank,model_,keys):
    n=len(bank)
    titles=[r['q'].strip().split('\n')[0] for r in bank]
    partner=np.roll(np.arange(n),-1)
    req=[t+' and '+titles[j] for t,j in zip(titles,partner)]
    full=make(bank,req)
    s=predict(model_,full,keys)
    first=ranks(s)[:,0]
    # Remove words explained by the first prediction. No join delimiter is provided.
    descriptions=[set(lex(r['patch']+' '+r['fail']).split()) for r in bank]
    residual=[' '.join(w for w in lex(t).split() if w not in descriptions[j]) for t,j in zip(req,first)]
    rem=predict(model_,make(bank,residual),keys)
    rem[np.arange(n),first]=-np.inf
    top=ranks(s)[:,:2]
    greedy=np.column_stack([first,ranks(rem)[:,0]])
    single=ranks(predict(model_,make(bank,titles),keys))[:,0]
    split=np.column_stack([single,single[partner]])
    gold=np.sort(np.column_stack([np.arange(n),partner]),1)
    return dict(title=int((single==np.arange(n)).sum()),**{name:int((np.sort(p,1)==gold).all(1).sum())
        for name,p in [('pooled',top),('residual',greedy),('given',split)]})

def run():
    assert __debug__
    for line in (D/'frozen.txt').read_text(encoding='utf-8-sig').splitlines():
        name,sha=line.split()
        assert hashlib.sha256((D/name).read_bytes()).hexdigest()==sha.lower()
    start=time.perf_counter()
    sets=datasets()
    inventory={k:{r:len(t) for r,t in rows.items()} for k,rows in sets.items()}
    print('sampled',[(k,len(v),sum(v.values())) for k,v in inventory.items()],flush=True)
    (D/'inventory.json').write_text(json.dumps(inventory,indent=2))
    t={r:make(bank,extended=False) for r,bank in sets['official'].items()}
    trained=model(t,['code'])
    shuffled=model(t,['code'],shuffle=True)
    del t
    print('official models ready',round(time.perf_counter()-start,1),flush=True)
    archive={r:make(bank) for r,bank in sets['historical'].items()}
    print('outcome banks ready',round(time.perf_counter()-start,1),flush=True)
    result={};trace=[]
    for repo,bank in sets['verified'].items():
        n=len(bank)
        x=make(bank)
        estimates=baseline(x)
        estimates['code_official']=predict(trained,x,['code'])
        estimates['wrong_links']=predict(shuffled,x,['code'])
        for label,keys in [('code',['code']),('outcomes',['fail']),('grounded',['code','fail']),('with_tests',['code','fail','tests'])]:
            clf=model(archive,keys,repo)
            estimates[label]=predict(clf,x,keys)
            if label=='grounded':
                rot=np.roll(x['fail'],1,axis=1)
                estimates['rotated']=predict(clf,dict(x,fail=rot),keys)
                estimates['unchanged']=predict(clf,dict(x,fail=x['passing']),keys)
                pair=joined(bank,clf,keys)
        table={};entries=[dict(id=r['key'],repo=repo,tests=r['n_fail'],control=r['n_control'],predictions={}) for r in bank]
        for label,s in estimates.items():
            idx=ranks(s)
            true=np.argmax(idx==np.arange(n)[:,None],1)+1
            ties=(s==s.max(1,keepdims=True)).sum(1)>1
            table[label]=dict(one=int((true==1).sum()),three=int((true<=3).sum()),ties=int(ties.sum()))
            for i,e in enumerate(entries):
                e['predictions'][label]=[bank[idx[i,0]]['key'],int(true[i]),bool(ties[i])]
        trace.extend(entries)
        result[repo]=dict(n=n,scores=table,pair=pair)
        print(repo,n,'code/grounded/rotated',*[table[k]['one'] for k in ['code','grounded','rotated']],flush=True)
    (D/'predictions.json').write_text(json.dumps(trace))
    (D/'projects.json').write_text(json.dumps(result,indent=2))
    print('seconds',round(time.perf_counter()-start,2))
if __name__=='__main__':
    with threadpool_limits(limits=2):run()
