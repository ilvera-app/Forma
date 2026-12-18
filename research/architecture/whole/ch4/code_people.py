"""Static readability judgments from the original, row-level archive. Never execute snippets."""
from repeated import *
import zipfile,itertools
from sklearn.feature_extraction.text import TfidfVectorizer
READ=ROOT.parent/'readability'
sys.path.insert(0,str(READ))
from corpus import features,cluster,signature
ZIP=READ/'raw/DatasetDorn.zip'
def catalog():
    assert sha(ZIP)=='56df86ae823f2a8953b84e5dd143d0058a1239ce4cfac7764efd48ba8e439346'
    ids=None
    grades=[];items=[];where=[]
    with zipfile.ZipFile(ZIP) as z:
        assert sum(f.file_size for f in z.infolist())<3000000
        for label in ('java','cuda','python'):
            prefix=f'dataset/snippets/{label}/'
            names=sorted([f for f in z.namelist()if f.startswith(prefix)and f.endswith('.jsnp')],key=lambda s:int(Path(s).stem))
            items.extend([z.read(f).decode('utf8','replace') for f in names])
            where.extend([label]*len(names))
            raw=[row.split(',') for row in z.read('dataset/scores/'+label+'.csv').decode().splitlines()]
            assert all(len(q)==len(names)+1 for q in raw)
            keys=[int(x[0]) for x in raw]
            if ids is None:ids=keys
            assert ids==keys and len(set(keys))==len(keys)==5468
            grades.append(np.array([[int(v) if v else 0 for v in x[1:]] for x in raw],np.int8))
    ratings=np.hstack(grades)
    assert ratings.shape==(5468,360) and (ratings>0).sum()==76741 and ratings.min()==0 and ratings.max()==5
    stamps=[signature(s) for s in items]
    tags,links=cluster(stamps)
    _,group=np.unique(tags,return_inverse=True)
    total=len(set(tags))
    rng=np.random.default_rng(774103)
    panel=rng.permutation(total)[group]%2
    n=len(ratings)
    a,b,c=np.split(rng.permutation(n),[int(n*.65),int(n*.80)])
    measured=[features(s) for s in items]
    info=dict(n=n,sites=len(items),groups=total,duplicates=links,sides=np.bincount(panel).tolist(),people=list(map(len,[a,b,c])))
    return ratings,(a,b,c),np.array(where),stamps,measured,group,panel,info

def support_kernels(measures,stamps,train):
    pieces=[]
    for name in ('base','names','operators','layout'):
        raw=np.array([r[name] for r in measures])
        v=np.sign(raw)*np.log1p(abs(raw))
        z=((v-v[train].mean(0))/v[train].std(0).clip(min=1.e-6)).clip(-4,4)
        pieces.append(scaled(z@z.T,train))
    stream=[s[1] for s in stamps]
    model=TfidfVectorizer(analyzer='char',ngram_range=(2,5),sublinear_tf=True,min_df=2)
    model.fit([stream[i]for i in train])
    matrix=model.transform(stream)
    pieces.append(scaled((matrix@matrix.T).toarray(),train))
    signal=sum(pieces)*.2
    diag=np.diag(signal)
    near=scaled(np.exp(-.6*(diag[None,:]+diag[:,None]-2*signal)),train)
    return .6*signal+.4*near,np.stack(pieces+[near])

def common(y,train,signal,known,measures):
    observed=np.arange(len(measures)) if known else train
    q=y[:,observed]
    mask=q>0
    assert mask.sum(0).min()>8
    rel=center(q,mask).sum(0)/mask.sum(0)
    if known:
        prior=rel
        pop=q.sum(0)/mask.sum(0)
    else:
        prior=signal[:,train]@solve(signal[np.ix_(train,train)]+.35*np.eye(len(train)),rel,assume_a='pos')
        pop=np.zeros(len(measures))
    return dict(shared=prior-prior[train].mean(),popularity=pop,convention=-np.diag(signal),brevity=-np.array([r['base'][1]for r in measures]))
def pins():
    paths=['code_people.py','code_people.md','repeated.py','../readability/corpus.py','../resampling.py']
    return {p:sha(ROOT/p)for p in paths}|dict(archive=sha(ZIP))
def predict_code():
    r,(a,b,c),langs,words,measures,g,side,info=catalog()
    outputs={}
    coefs={}
    for j in [0,1]:
        train=np.flatnonzero(side!=j)
        test=np.flatnonzero(side==j)
        assert not set(g[train])&set(g[test])
        kernel,ks=support_kernels(measures,words,train)
        base_data=r[a].astype('d')
        dev_data=r[b].astype('d')
        support=r[c].astype('d')
        dev_data[:,test]=0.
        support[:,test]=0.
        for tag in ('novel','known'):
            pop=base_data.copy()
            if tag=='novel':pop[:,test]=0.
            initial=common(pop,train,kernel,tag=='known',measures)
            prior=initial['shared']
            weights=fit(dev_data,prior,ks,train,g)
            coefs[tag+str(j)]=weights.tolist()
            values=modifiers(support,support>0,prior,ks)@weights
            for key,score in (initial|dict(personal=values,exchanged=np.roll(values,1,0))).items():
                saved=outputs.setdefault(tag+'-'+key,np.zeros_like(support))
                saved[:,test]=np.broadcast_to(score,support.shape)[:,test]
    assert all(np.isfinite(v).all() for v in outputs.values())
    dest=CACHE/'code-predictions.npz'
    if dest.exists():
        prior=np.load(dest)
        assert all(np.array_equal(v,prior[k]) for k,v in outputs.items())
    else:np.savez(dest,**outputs)
    put(ROOT/'code-predictions.json',dict(digest=sha(dest),info=info,coefs=coefs,lock=sha(ROOT/'code-lock.json')))
    print(info,flush=True)
def score_code():
    doc=load(ROOT/'code-predictions.json')
    assert doc['lock']==sha(ROOT/'code-lock.json') and doc['digest']==sha(CACHE/'code-predictions.npz')
    out=np.load(CACHE/'code-predictions.npz')
    r,(a,b,c),lang,stamps,measures,group,side,info=catalog()
    assert info==doc['info']
    q=r[c]
    rows=[]
    for i,resp in enumerate(q):
        for l,h in itertools.combinations(np.flatnonzero(resp),2):
            if lang[l]==lang[h] and side[l]==side[h] and group[l]!=group[h]:
                n=np.sum((side!=side[l])&(resp>0))
                rows.append([i,l,h,n])
    tab=np.array(rows)
    i,l,h,n=tab.T
    keep=q[i,l]!=q[i,h]
    i,l,h,n=tab[keep].T
    truth=np.sign(q[i,l]-q[i,h])
    counts=dict(n=len(i),ties=int((~keep).sum()),people=len(np.unique(i)),items=len(np.unique(np.r_[l,h])),support=float(n.mean()))
    print(counts,flush=True)
    report={}
    for tag in ('novel','known'):
        points={k.split('-')[1]:(1+np.sign(out[k][i,l]-out[k][i,h])*truth)*.5 for k in out.files if k.startswith(tag+'-')}
        best=max(['shared','popularity','convention','brevity'],key=lambda t:points[t].mean())
        main=points['personal']
        gains={k:main-p for k,p in points.items()if k in ['shared','exchanged',best]}
        metrics=comparisons(dict(**points,**{'vs_'+k:v for k,v in gains.items()}),i)
        summary={}
        for name,ids in [('departures',main!=points['shared']),('history',n>0),('no_history',n==0)]+[(s,lang[l]==s)for s in ('java','python','cuda')]:
            if ids.any():summary[name]=dict(n=int(ids.sum()),people=len(np.unique(i[ids])),points={k:float(v[ids].mean())for k,v in points.items()})
        okay=main.mean()>=.7 and gains[best].mean()>=.10 and all(metrics['vs_'+k]['lo']>0 for k in gains)
        report[tag]=dict(best=best,estimates=metrics,subsets=summary,numbers=bool(okay))
        print(tag,{k:tuple(round(v[a],4)for a in ('mean','lo','hi')) for k,v in metrics.items()},flush=True)
    put(ROOT/'code-people-results.json',dict(samples=counts,results=report,source=sha(ROOT/'code-predictions.json'),passes_chapter=False))
if __name__=='__main__':
    assert __debug__
    for cmd in sys.argv[1:]:
        if cmd=='freeze':put(ROOT/'code-lock.json',pins())
        elif cmd=='forecast':
            assert load(ROOT/'code-lock.json')==pins()
            predict_code()
        elif cmd=='score':
            assert load(ROOT/'code-lock.json')==pins()
            score_code()
        else:raise ValueError(cmd)
