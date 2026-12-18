"""Autonomous screen assessment and separately assisted revision from a human critique."""
from screen import D,RAW,AXES,load,put,sha,np,Counter,json,sys,time
from sklearn.ensemble import ExtraTreesRegressor
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import StandardScaler,normalize
from sklearn.linear_model import Ridge
from scipy.special import expit
from scipy.spatial.distance import cdist
from scipy import sparse
import math,os
PREFIXES=('base','extra','spatial','probe')

def panel(name):
    return load(RAW/(name+'-rows.json'))

def responses(name,exclude_first=False):
    return np.stack([np.nanmean(np.array(group[int(exclude_first):],float),axis=0)
                  if len(group)>int(exclude_first) else np.full(5,np.nan)
                  for group in load(RAW/(name+'-targets.json'))])

def address(name):return np.array([s['index'] for s in panel(name)],int)

def cohort(name):
    before=set()
    for part in ['cluster','project','screen']:
        sets=[]
        for split in ('fit','dev','test'):
            values={s[part] for s in load(RAW/'splits.json') if s['split']==split}
            assert all(not x&values for x in sets)
            sets.append(values)
    ids=address(name)
    return {k:np.load(RAW/(k+'.npy'),allow_pickle=False)[ids] for k in PREFIXES}

def normalized(a,b):
    scale=StandardScaler().fit(a)
    return [np.clip(scale.transform(x).astype('d'),-4.,4.) for x in (a,b)]

def smooth(features,eval_in,Y,regularizer=1.5):
    train,pred=normalized(features,eval_in)
    def gram(a,b):
        # Nonlinear and linear similarity on the same features. No test-set centering.
        return .25*(a@b.T)/a.shape[1]+.75*np.exp(-.6*cdist(a,b,'sqeuclidean')/a.shape[1])
    w=np.linalg.solve(gram(train,train)+regularizer*np.eye(len(train)),Y-Y.mean(0))
    return Y.mean(0)+gram(pred,train)@w

def forest(a,b,y,seed=421,leaf=6,trees=160):
    m=ExtraTreesRegressor(n_estimators=trees,min_samples_leaf=leaf,max_features=.15,
                              n_jobs=1,random_state=seed).fit(a,y)
    return m.predict(b)

def priors(a,b,y):
    norm,z=normalized(a,b)
    mean=y.mean(0)
    common=np.median(norm,axis=0)
    winners=[np.mean(norm[y[:,i]>=np.quantile(y[:,i],.8)],axis=0) for i in range(y.shape[1])]
    def proximity(center,k):
        d0=np.linalg.norm(norm-center,axis=1)
        d1=np.linalg.norm(z-center,axis=1)
        return mean[k]+.2*y[:,k].std()*(d0.mean()-d1)/max(1.e-9,d0.std())
    return dict(mean=np.tile(mean,(len(z),1)),
                popular=np.stack([proximity(winners[k],k)for k in range(5)],axis=1),
                typical=np.stack([proximity(common,k)for k in range(5)],axis=1))

def unassisted(train,test,y):
    assert np.isfinite(y).all()
    results=priors(train['base'],test['base'],y)
    results['tech']=forest(train['probe'],test['probe'],y)
    results['old_features']=forest(train['base'],test['base'],y)
    z=np.hstack([train[k] for k in ('base','extra')])
    x=np.hstack([test[k] for k in ('base','extra')])
    results['spatial']=smooth(train['spatial'],test['spatial'],y)
    results['hierarchy']=smooth(z,x,y)
    results['tree']=forest(z,x,y)
    results['solo']=np.stack([forest(z,x,y[:,j],seed=421,trees=96) for j in range(5)],axis=1)
    results['permuted']=smooth(z,x,np.random.default_rng(763).permutation(y,axis=0))
    results['blend']=.5*results['tree']+.25*results['spatial']+.25*results['hierarchy']
    return results

def reviews(name):
    a=load(RAW/(name+'-assisted.json'))
    return [r['critique'] for r in a],np.array([r['opinion'] for r in a],dtype=float)

def assisted(name,unassisted_estimate):
    prev,_=reviews('fit')
    shown,first=reviews(name)
    labels=responses('fit',True)
    ymean=np.nanmean(labels,axis=0)
    first=np.where(np.isfinite(first),first,ymean)
    train=np.isfinite(labels).all(1)&np.array([bool(s) for s in prev])
    vector=TfidfVectorizer(strip_accents='unicode',min_df=3,lowercase=True,ngram_range=(1,2),sublinear_tf=True)
    a=vector.fit_transform([s for i,s in enumerate(prev) if train[i]])
    b=vector.transform(shown)
    target=labels[train]
    critic=Ridge(alpha=1.6,solver='lsqr',tol=1.e-7).fit(a,target)
    reading=critic.predict(b)
    missing=np.array([not s for s in shown])
    reading[missing]=unassisted_estimate[missing]
    other=np.random.default_rng(48291).permutation(len(shown))
    shuffled=critic.predict(b[other])
    return dict(initial=unassisted_estimate,first_rating=first,critique=reading,updated=.5*(reading+unassisted_estimate),
                shuffled=.5*(shuffled+unassisted_estimate),informed=.5*first+.5*unassisted_estimate)

def predict(name):
    y=responses('fit')
    before=unassisted(cohort('fit'),cohort(name),y)
    if name=='test':
        path=RAW/'autonomous.json'
        if not path.exists():
            with path.open('x') as out:
                json.dump({k:v.tolist() for k,v in before.items()},out,allow_nan=False)
        saved=load(path)
        assert saved.keys()==before.keys()
        for k in saved:assert np.array_equal(before[k],saved[k])
    after=assisted(name,before['blend'])
    return {'screen':before,'assisted':after}

def restore(name):return {phase:{k:np.asarray(p) for k,p in forecasts.items()}
                           for phase,forecasts in load(RAW/(name+'-estimates.json')).items()}

def estimate(name):
    status=predict(name)
    path=RAW/(name+'-estimates.json')
    for phase in status.values():
        for k,x in phase.items():assert x.shape==(len(panel(name)),5) and np.isfinite(x).all()
    if path.exists():
        for phase,forecast in restore(name).items():
            for k,x in forecast.items():assert np.allclose(x,status[phase][k],atol=1.e-8)
    else:put(path,{phase:{k:p.tolist() for k,p in forecasts.items()} for phase,forecasts in status.items()})
    return sha(path)

def comparisons(y,a,b):
    diff=y[a]-y[b]
    return np.where(abs(diff)<1.e-10,0,np.sign(diff))

def measure(rows,actual,guesses,axis):
    k=axis
    take=np.flatnonzero(np.isfinite(actual[:,k]))
    y=actual[:,k][take]
    groups=np.array([rows[i]['cluster']for i in take])
    projects=np.array([rows[i]['project']for i in take])
    group,ix=np.unique(groups,return_inverse=True)
    apps,ax=np.unique(projects,return_inverse=True)
    a,b=np.triu_indices(len(y),1)
    a,b=a[projects[a]!=projects[b]],b[projects[a]!=projects[b]]
    verdict=comparisons(y,a,b)
    tie=int((verdict==0).sum())
    a,b=a[verdict!=0],b[verdict!=0]
    verdict=verdict[verdict!=0]
    hard=abs(y[a]-y[b])>=2.-1.e-9
    scores={}
    hooks={}
    for name,p in guesses.items():
        prediction=p[take,k]
        trials=comparisons(prediction,a,b)
        hit=(verdict*trials+1)/2.
        err=abs(prediction-y)
        scores[name]=dict(rate=float(hit.mean()),mae=float((np.bincount(ax,weights=err)/np.bincount(ax)).mean()),
                    strong=float(hit[hard].mean()) if hard.any() and k<=2 else None,
                    predicted_tie=int((trials==0).sum()),score=float(hit.sum()))
        hooks[name]=hit
    data=dict(cases=len(y),pairs=len(a),ties=tie,large_gaps=int(hard.sum()) if k<=2 else None,
              families=len(group),apps=len(apps),scores=scores)
    return data,(ix[a],ix[b],hooks)

def uncertainty(links,primary,others):
    a,b,h=links
    n=max(a.max(),b.max())+1
    rng=np.random.default_rng(1526)
    weight=rng.multinomial(n,np.full(n,1./n),size=5000).astype(float)
    def total(v):
        square=np.bincount(a*n+b,weights=v,minlength=n*n).reshape(n,n)
        square[np.diag_indices(n)]=0
        # A family drawn several times contributes each of its internal comparisons once per copy.
        diagonal=np.bincount(a[a==b],weights=v[a==b],minlength=n)
        return ((weight@square)*weight).sum(1)+weight@diagonal
    denom=total(np.ones(len(a)))
    rates={k:total(h[k])/denom for k in [primary]+list(others)}
    delta=rates[primary]-np.max([rates[k]for k in others],axis=0)
    return dict(primary=primary,against=others,rate=np.quantile(rates[primary],[.025,.975]).tolist(),
              advantage=np.quantile(delta,[.025,.975]).tolist())

def grade(name):
    result={}
    rows=panel(name)
    for phase,forecasts in restore(name).items():
        y=responses(name,phase=='assisted')
        results={}
        for i,k in enumerate(AXES):
            info,links=measure(rows,y,forecasts,i)
            if i==0:
                if phase=='screen':
                    info['uncertainty']=uncertainty(links,'blend',['typical','popular'])
                    info['controls']=uncertainty(links,'blend',['old_features','tech','solo'])
                else:info['uncertainty']=uncertainty(links,'updated',['initial','shuffled'])
                print(phase,info['pairs'],[(k,round(v['rate'],4)) for k,v in info['scores'].items()],flush=True)
            results[k]=info
        result[phase]=results
    pos=restore(name)['screen']['blend']
    y=responses(name)
    a,b=np.triu_indices(len(y),1)
    areas=np.array([r['project'] for r in rows])
    diff=comparisons(y[:,1],a,b)*comparisons(y[:,2],a,b)<0
    valid=diff&(areas[a]!=areas[b])
    a,b=a[valid],b[valid]
    pred=comparisons(pos[:,1],a,b)*comparisons(pos[:,2],a,b)<0
    both=(comparisons(pos[:,1],a,b)==comparisons(y[:,1],a,b))&(comparisons(pos[:,2],a,b)==comparisons(y[:,2],a,b))
    result['opposite_axes']=dict(cases=len(a),predicted_split=int(pred.sum()),both_right=int(both.sum()))
    result['release']=False
    return result

def pins():
    paths=['reliability.py','reliability.md','reliability-dev.json','development.json',
           'screen.py','acquire.py','opinions.py','sources.json','protocol.md','population.json','raw/verified.json','raw/splits.json',
           'raw/uicrit.csv']+['raw/'+k+'.npy' for k in PREFIXES]+['raw/'+k+'-'+t+'.json'for k in ('fit','dev','test')
                                                              for t in ('rows','targets','assisted')]
    return {s:sha(D/s) for s in paths}

if __name__=='__main__':
    assert __debug__
    mode=sys.argv[1]
    if mode=='dev':
        print(estimate('dev'))
        put(D/'development.json',grade('dev'))
    elif mode=='freeze':
        with (D/'lock.json').open('x') as out:json.dump(pins(),out,indent=2)
    elif mode=='predict':
        assert load(D/'lock.json')==pins()
        digest=estimate('test')
        with (D/'forecast.json').open('x') as out:json.dump(dict(source=sha(D/'lock.json'),predictions=digest,autonomous=sha(RAW/'autonomous.json')),out)
    elif mode=='grade':
        assert load(D/'lock.json')==pins()
        assert load(D/'forecast.json')==dict(source=sha(D/'lock.json'),predictions=sha(RAW/'test-estimates.json'),autonomous=sha(RAW/'autonomous.json'))
        assert load(RAW/'autonomous.json')==load(RAW/'test-estimates.json')['screen']
        put(D/'results.json',grade('test'))
    else:raise ValueError(mode)
