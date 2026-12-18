"""Can a second candidate serve perspectives the first one missed? No grades as planner inputs."""
import os
for variable in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[variable]='1'
from view_score import *
from itertools import combinations
BASE=ROOT.parent/'preference/raw'
def pins():
    paths=['alternatives.md','alternatives.py','second_score.py','perspectives.py','view_score.py','repeated.py',
        'code_people.py','panels-code.json','panels-sites.json','visual-design.json','design-committed.json',
        '../preference/raw/test-cases.json','../resampling.py']
    return {f:sha(ROOT/f)for f in paths}
def distances(kernel):
    d=np.diag(kernel)
    return np.sqrt(np.maximum(0,d[:,None]+d[None,:]-2*kernel))
def choose(panel,w,prior,distance,keys,noise,extra=None):
    assert np.isfinite(panel).all() and (w>=0).all() and abs(w.sum()-1)<1.e-7
    n=len(panel)
    assert n>=4 and len(set(keys))==len(keys)
    def pair(values):return np.lexsort((keys,-np.round(values,11)))[:2].tolist()
    score=panel@w
    top,nxt=pair(score)
    def candidate(values):
        u=values.copy()
        u[top]=-np.inf
        return pair(u)[0]
    gain=np.maximum(0,panel-panel[top])@w
    spread=distance[top]
    base_gain=np.maximum(0,panel-panel[top])@prior
    left,right=np.triu_indices(n,1)
    optimum=np.maximum(panel[left],panel[right])@w
    rank=np.lexsort((np.maximum(keys[left],keys[right]),np.minimum(keys[left],keys[right]),-np.round(optimum,11)))
    k=rank[0]
    a,b=int(left[k]),int(right[k])
    if score[a]<score[b]or(score[a]==score[b]and keys[a]>keys[b]):a,b=b,a
    picks=dict(ranked=[top,nxt],different=[top,candidate(spread)],random=[top,candidate(noise)],
              initial=[top,candidate(base_gain)],gain=[top,candidate(gain)],joint=[a,b])
    for key,v in (extra or {}).items():picks[key]=pair(v)
    assert all(0<=a<n and 0<=b<n and a!=b for a,b in picks.values())
    assert (np.maximum(panel[a],panel[b])@w)+1.e-8>=score[top]+gain.max()
    assert abs(gain[picks['gain'][1]]-gain.max())<1.e-8
    return picks
def check():
    rng=np.random.default_rng(3751)
    for n in range(4,17):
        for tag in range(30):
            panel=rng.normal(size=(n,9))
            if tag%4==0:panel=np.round(panel)
            if tag==1:panel*=0
            w=rng.dirichlet(np.ones(9));prior=rng.dirichlet(np.ones(9))
            signal=rng.normal(size=(n,6))
            d=distances(signal@signal.T)
            keys=np.arange(n);noise=rng.random(n)
            r=choose(panel,w,prior,d,keys,noise)
            p=keys[::-1]
            flipped=choose(panel[p],w,prior,d[np.ix_(p,p)],p,noise[p])
            assert all(p[v].tolist()==r[k]for k,v in flipped.items())
            def reward(c):return sum(max(panel[a,j] for a in c)*wj for j,wj in enumerate(w))
            assert abs(reward(r['joint'])-max(map(reward,combinations(keys,2))))<1.e-8
            first=r['ranked'][0]
            assert abs(reward(r['gain'])-max(reward([first,i])for i in keys if i!=first))<1.e-8
    return 390
def record(scope,idx,values,w,pi,kernel,keys,rng,extra=None):
    dist=distances(kernel[np.ix_(idx,idx)])
    noise=rng.random(len(idx))
    pick=choose(values,w,pi,dist,keys,noise,extra)
    a=np.arange(len(idx))[::-1]
    flipped=choose(values[a],w,pi,dist[np.ix_(a,a)],keys[a],noise[a],{k:v[a]for k,v in (extra or {}).items()})
    assert all(a[v].tolist()==pick[k] for k,v in flipped.items())
    pairs={k:dict(ids=v,delta=float(dist[v[0],v[1]]))for k,v in pick.items()}
    return dict(scope=scope,idx=idx.tolist(),selected=pairs)
def people(name):
    old,models=load_views(name)
    truths=old['views50-posterior']
    x,y,(_,_,people),side,group,lang,features,_=data(name)
    rng=np.random.default_rng(895171)
    out=[]
    for held in (0,1):
        train=np.flatnonzero(side!=held)
        panel=models[f'views50_{held}_panel']
        pi=models[f'views50_{held}_prior']
        temp,gain=models[f'views50_{held}_temperature']
        past=average(x[np.ix_(people,train)],y[np.ix_(people,train)])
        likelihood=loss((past>0).astype('d'),past,panel[train])
        weights=softmax(np.log(pi)-likelihood/(2*temp),axis=1)
        style=basis(*features,train)[0] if name=='sites'else code.support_kernels(*features,train)[0]
        avg=panel@pi
        profiles=avg[:,None]+gain*(panel-avg[:,None])
        mask=y[people]>0
        for num,w in enumerate(weights):
            for tag in np.unique(lang):
                ix=np.flatnonzero(mask[num]&(side==held)&(lang==tag))
                _,pos=np.unique(group[ix],return_index=True)
                ix=ix[np.sort(pos)]
                if len(ix)<4:continue
                assert np.allclose(profiles[ix]@w,truths[num,ix],atol=2.e-6)
                out.append(record([num,held,str(tag)],ix,profiles[ix],w,pi,style,ix,rng))
    return out
def transfer():
    rng=np.random.default_rng(884921)
    x,y,(a,b,c),deep,thumb,side,group,_=setup()
    answers=average(x[a],y[a])
    path=CACHE/'visual-design.npz'
    assert sha(path)==load(ROOT/'visual-design.json')['cache']
    with np.load(path)as z:
        names=z['ids'].tolist()
        seen=np.concatenate([deep,z['signals'].astype(float)])
        color=np.r_[thumb,z['rgb'].reshape(len(names),-1).astype(float)/255.]
    train=np.arange(len(deep))
    common,x0=response('sites',answers,(seen,color),train)
    coeff,prior=specialize((answers>0).astype(float),answers,x0[train],common[train],50,571441)
    profiles=x0@coeff.T+common[:,None]
    assert np.allclose(profiles@prior,common)
    kernel=basis(seen,color,train)[0]
    # The ranking controls are frozen earlier forecasts. No task labels enter here.
    assert sha(CACHE/'designer-forecasts.json')==load(ROOT/'design-committed.json')['forecasts']
    controls=load(CACHE/'designer-forecasts.json')
    out=[]
    for j,row in enumerate(load(BASE/'test-cases.json')):
        if row['axis']!='preference':continue
        ix=np.array([names.index(s)+len(train)for s in row['choices']])
        alternatives={k:np.array(controls[j][k])for k in ('personal','population','popular')}
        out.append(record([j,row['cluster'],row['track']],ix,profiles[ix],prior,prior,kernel,ix,rng,alternatives))
    assert len(out)==150
    return out
def forecast_slate(domain):
    assert pins()==load(ROOT/'alternatives-lock.json')
    events=transfer()if domain=='design'else people(domain)
    f=CACHE/f'sets-{domain}.json'
    put(f,events)
    put(ROOT/f'sets-{domain}.json',dict(lock=sha(ROOT/'alternatives-lock.json'),digest=sha(f),n=len(events)))
    print('frozen',domain,len(events),flush=True)
if __name__=='__main__':
    assert __debug__ and check()==390
    put(ROOT/'alternatives-lock.json',pins())
    for k in sys.argv[1:]:forecast_slate(k)
