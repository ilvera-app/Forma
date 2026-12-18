"""Which engineered and learned features order unknown human readability ratings?"""
from corpus import *
from sklearn.ensemble import ExtraTreesRegressor,HistGradientBoostingRegressor
from scipy.stats import rankdata
from scipy.spatial.distance import cdist
from scipy.linalg import solve
from scipy.special import ndtr
import time,psutil,json
SEEDS=[312,813,1503,2160,2329]
SIMPLE=['short','complex','punctuation','regular','convention','tokens','identifiers','characters','best_coordinate']
MAIN='joint'
def pins():
    paths=['evaluate.py','corpus.py','inventory.json','protocol.md','source.json','decision.md','development.json',
            'raw/controls.json']+['raw/'+k+'.npy'for k in ('base','names','operators','layout')]
    paths+=['raw/'+k+'-ratings.json'for k in ('fit','dev','test')]
    return {f:sha(D/f)for f in paths}
def observations():
    m=load(D/'inventory.json')
    assert m['source']==sha(D/'source.json')and sha(D/'corpus.py')==m['method']
    assert m['inputs']==sha(RAW/'controls.json')
    meta=load(RAW/'controls.json')
    x={}
    for k,(w,h)in m['features'].items():
        file=RAW/(k+'.npy')
        assert sha(file)==h
        x[k]=np.load(file,allow_pickle=False)
    return meta,x
def ids(meta,p):return np.array([i for i,r in enumerate(meta)if r['part']==p],int)
def labels(part):
    file=RAW/(part+'-ratings.json')
    assert load(D/'inventory.json')['info'][part]['sha']==sha(file)
    return np.array(load(file),float)
def scale(x,z):
    center=x.mean(0)
    deviation=x.std(0).clip(min=.00001)
    return [((m-center)/deviation).clip(-4,4)for m in (x,z)]
def rank(y):
    if len(y)<2:return np.zeros_like(y)
    return (rankdata(y)-.5)/len(y)-.5
def kernel(x,z,y,reg=1.6):
    def k(b):
        return .35*b@x.T+.65*np.exp(-.4*cdist(b,x,'sqeuclidean'))
    return k(z)@solve(k(x)+reg*np.eye(len(y)),y,assume_a='pos')
def forest(x,z,y,seed,trees=160):
    return ExtraTreesRegressor(n_estimators=trees,n_jobs=1,min_samples_leaf=4,max_features=.16,
            random_state=seed).fit(x,y).predict(z)
def transform(x,train,test,which):
    a=[];b=[]
    for k in which:
        matrix=x[k]
        red=np.sign(matrix)*np.log1p(abs(matrix))
        p,q=scale(red[train],red[test])
        factor=math.sqrt(len(which)*p.shape[1])
        a.append(p/factor);b.append(q/factor)
    return np.hstack(a),np.hstack(b)

def predict(part):
    meta,x=observations()
    fit=['fit'] if part=='dev'else ['fit','dev']
    assert part not in fit
    train=np.concatenate([ids(meta,f)for f in fit])
    test=ids(meta,part)
    y=np.concatenate([rank(labels(f)) for f in fit])
    assert not {meta[k]['family']for k in train}&{meta[k]['family']for k in test}
    base=x['base'][test]
    probe=np.array([meta[k]['study']for k in test],float)
    assert np.isfinite(probe).all()
    required=['base','layout','operators','names']
    a,b=transform(x,train,test,required)
    free={'short':-base[:,2],'complex':-probe[:,1],'punctuation':-base[:,7],
          'regular':-base[:,8],'convention':-np.linalg.norm(b-np.median(a,axis=0),axis=1),
          'characters':-base[:,0],'tokens':-base[:,1],'identifiers':-base[:,4]}
    centered=rankdata(a,axis=0)
    centered-=centered.mean(0)
    association=(centered.T@y)/np.linalg.norm(centered,axis=0).clip(min=1.e-6)
    strongest=abs(association).argmax()
    free['best_coordinate']=np.sign(association[strongest])*b[:,strongest]
    pool=np.stack([forest(a,b,y,s)for s in SEEDS])
    results={**free,**{'seed'+str(i):p for i,p in enumerate(pool)},'tree':pool.mean(0),
             'kernel':kernel(a,b,y)}
    results['joint']=.5*(results['tree']+results['kernel'])
    shuffled=np.random.default_rng(1284).permutation(y)
    results['scrambled']=.5*(forest(a,b,shuffled,891)+kernel(a,b,shuffled))
    for label,which in [('size',['base']),('style',['layout']),('structure',['operators']),
                        ('naming',['names']),('content',['operators','names']),('without_size',required[1:])]:
        p,q=transform(x,train,test,which)
        results[label]=.5*(forest(p,q,y,674)+kernel(p,q,y))
    for k in (1,2,4):
        estimates=[]
        for seed in SEEDS:
            index=np.random.default_rng(seed).permutation(len(train))[:len(train)*k//8]
            p,q=transform(x,train[index],test,required)
            estimates.append(.5*(forest(p,q,y[index],seed,88)+kernel(p,q,y[index])))
        results['part'+str(k)]=np.stack(estimates).mean(0)
    assert all(v.shape==(len(test),) and np.isfinite(v).all() for v in results.values())
    return {k:x.tolist()for k,x in results.items()}

def estimate(z,tags,lower,upper,verdict,deep,family,draw):
    out={};valid={}
    groups,ix=np.unique(family,return_inverse=True)
    for k,p in z.items():
        x=np.asarray(p)
        d=x[lower]-x[upper]
        score=(1+np.sign(np.where(abs(d)<1.e-10,0.,d))*verdict)/2.
        assert np.isfinite(score).all()
        out[k]=dict(agree=float(score.mean()),hard=float(score[deep].mean())if deep.any()else None,
                 ties=int((score==.5).sum()))
        if k in SIMPLE+[MAIN,'size','tree','kernel','without_size','scrambled']:valid[k]=score
    # Vectorized resampling uses pair weights from repeated full families, including internal pairs once per copy.
    keep=np.unique(np.r_[ix[lower],ix[upper]])
    draw=draw[:,keep]
    size=len(keep)
    a,b=np.searchsorted(keep,ix[lower]),np.searchsorted(keep,ix[upper])
    def total(hit):
        same=a==b
        mat=np.bincount(a*size+b,weights=hit,minlength=size*size).reshape(size,size)
        diag=mat.diagonal().copy()
        mat[np.diag_indices(size)]=0
        return ((draw@mat)*draw).sum(1)+draw@diag
    den=total(np.ones(len(a)))
    stats={k:total(v)/den for k,v in valid.items()}
    return out,stats

def contrast(boot,others):
    dist=boot[MAIN]
    diff=dist-np.maximum.reduce([boot[k]for k in others])
    return dict(order=np.quantile(dist,[.025,.975]).tolist(),difference=np.quantile(diff,[.025,.975]).tolist(),
              compared=others,individual={k:np.quantile(dist-boot[k],[.025,.975]).tolist()for k in others})
def assess(part):
    meta,_=observations();take=ids(meta,part)
    z=load(RAW/(part+'-predictions.json'))
    y=labels(part)
    assert len(y)==len(take) and np.isfinite(y).all()
    family=np.array([meta[i]['family']for i in take])
    all_groups,ix=np.unique(family,return_inverse=True)
    n=len(all_groups)
    w=np.random.default_rng(2891).multinomial(n,[1/n]*n,size=5000).astype(float)
    names=np.array([meta[i]['setting']for i in take])
    scores={}
    blocks=[]
    for tag in sorted(set(names)):
        chosen=np.flatnonzero(names==tag)
        if len(chosen)<2:continue
        i,j=np.triu_indices(len(chosen),1)
        a,b=chosen[i],chosen[j]
        verdict=np.sign(y[a]-y[b])
        eq=int((verdict==0).sum())
        a,b=a[verdict!=0],b[verdict!=0]
        if len(a)==0:continue
        hard=abs(y[a]-y[b])>=1.-1.e-9
        out,boot=estimate(z,names,a,b,verdict[verdict!=0],hard,family,w)
        blocks.append(boot)
        scores[tag]=dict(n=len(chosen),different=len(a),ties=eq,large=int(hard.sum()),scores=out,interval=contrast(boot,SIMPLE))
    overall={k:float(np.mean([v['scores'][k]['agree']for v in scores.values()])) for k in z}
    pooled={k:np.mean([p[k]for p in blocks],axis=0)for k in blocks[0]}
    primary=contrast(pooled,SIMPLE)
    comparison=contrast(pooled,['size','tree','kernel','without_size','scrambled'])
    effects=overall[MAIN]-max(overall[k]for k in SIMPLE)
    for k,r in scores.items():
        print(k,r['n'],r['different'],round(r['scores'][MAIN]['agree'],4),
              max((round(r['scores'][j]['agree'],4),j)for j in SIMPLE),flush=True)
    print('overall',[(k,round(v,4)) for k,v in overall.items()])
    meets=overall[MAIN]>=.7 and effects>=.1 and primary['difference'][0]>0
    return dict(part=part,groups=n,overall=overall,by_setting=scores,uncertainty=primary,comparison=comparison,
               advantage=effects,threshold_met=bool(meets),verified_human_preference=False)

def forecast(part):
    start=time.perf_counter()
    y=predict(part)
    dest=RAW/(part+'-predictions.json')
    put(dest,y)
    print('forecast',part,round(time.perf_counter()-start,1),psutil.Process().memory_info().peak_wset/2**20,flush=True)
    return sha(dest)
if __name__=='__main__':
    assert __debug__
    stage=sys.argv[1]
    if stage=='dev':
        forecast('dev')
        put(D/'development.json',assess('dev'))
    elif stage=='freeze':
        assert not (RAW/'test-predictions.json').exists()
        with (D/'lock.json').open('x')as f:json.dump(pins(),f,indent=2)
    elif stage=='predict':
        assert pins()==load(D/'lock.json')
        result=forecast('test')
        put(D/'forecast.json',dict(data=result,locked=sha(D/'lock.json')))
    elif stage=='grade':
        assert pins()==load(D/'lock.json')
        assert load(D/'forecast.json')==dict(data=sha(RAW/'test-predictions.json'),locked=sha(D/'lock.json'))
        put(D/'results.json',assess('test'))
    else:raise ValueError(stage)
