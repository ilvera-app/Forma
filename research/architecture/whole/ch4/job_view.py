"""Turn current client work, its visible content and a supplied instruction into comparable observations."""
from frontier_inputs import P,ROOT,CACHE,query,sha,load,put,sys
import numpy as np
import csv
from scipy.linalg import solve
from sklearn.feature_extraction.text import TfidfVectorizer
from collections import defaultdict

def ratings(target):
    raw=CACHE/'visual-pages.npz'
    assert sha(raw)==load(ROOT/'visual-pages.json')['cache']
    data=np.load(raw)
    ids=data['ids'].tolist()
    scores={}
    for file in ('train_means_list.csv','test_list.csv'):
        with (CACHE/'calista/ratings'/file).open()as table:
            for row in csv.DictReader(table):
                k=ids.index(row['image'][1:].replace('_resized/','/'))
                assert k not in scores
                scores[k]=float(row['mean_score'])
    ref=data['signals'][list(scores)].astype(float)
    y=np.array(list(scores.values()))
    close=unit(target[:,0])@unit(ref[:,0]).T
    # Compare public screenshot features only. Filter before fitting transfer.
    keep=close.max(0)<=.985
    assert keep.sum()>=350
    ref=ref[keep]
    y=y[keep]
    def make(x,z):
        x,z=x-x.mean(0),z-x.mean(0)
        factor=np.mean((x*x).sum(1))**-.5
        return x*factor,z*factor
    train=[];after=[]
    for j,w in enumerate((.3,.22,.20,.14,.14)):
        a,b=make(ref[:,j],target[:,j])
        train.append(a*w**.5)
        after.append(b*w**.5)
    x,z=np.hstack(train),np.hstack(after)
    beta=solve(x@x.T+.35*np.eye(len(x)),(y-y.mean())/y.std(),assume_a='pos')
    return z@(x.T@beta),unit(z),dict(count=len(y),closest=float(close.max()))

def unit(x):
    return x/np.linalg.norm(x,axis=-1,keepdims=True).clip(min=1.e-10)
def normalize(x):
    return (x-x.mean(0))/x.std(0).clip(min=1.e-6)
def records(tag):
    markers=load(ROOT/('signals'+tag+'.json'))
    manifest=P/('screens'+tag+'.json')
    assert markers['screens']==sha(manifest)
    a=P/('features'+tag+'.npz')
    assert markers['data']==sha(a)
    enc=np.load(a)
    folder=load(manifest)
    assert folder['code']==sha(ROOT/'screen.cjs')
    details={}
    for item,label in markers['measurements'].items():
        loc=P/'screens'/(item+'.json')
        assert sha(loc)==label
        rec=load(loc)
        assert sha(loc.with_suffix('.png'))==rec['image']
        details[item]=rec
    return folder,enc,details

def build(tag=''):
    folder,features,observed=records(tag)
    measured=features['signals'].astype(float)
    imgs=features['visual'].astype(float)
    text=features['text'].astype(float)
    origin=features['tokens']
    keys=features['ids'].tolist()
    jobs=sorted(folder['rows'])
    briefs=dict(query('select task_slug,instruction from briefs where brief_public'))
    descriptions=sorted(briefs)
    alternate={key:descriptions[(j+1)%len(descriptions)]for j,key in enumerate(descriptions)}
    lexical=TfidfVectorizer(stop_words='english',ngram_range=(1,2),sublinear_tf=True,min_df=1)
    reference=lexical.fit_transform([briefs[n]for n in descriptions])
    labeled=lexical.transform([observed[k]['metrics']['text']for k in keys])
    words=(labeled@reference.T).toarray()
    relevance={}
    for j,name in enumerate(descriptions):
        prompts=text[origin==name]
        scores=imgs@prompts.T
        relevance[name]=np.stack([scores.mean(1),scores.max(1),words[:,j]],axis=1)
    value,style,comparison=ratings(measured)
    indices=defaultdict(list)
    for i,job in enumerate(jobs):indices[job.split('/')[1]].append(i)
    fields={};rows=[];valid=[];mask=[]
    for job in jobs:
        _,name,output=job.split('/')
        pair=folder['rows'][job]
        observed_ids=[k for k in pair if k is not None]
        if len(observed_ids)!=2:
            rows.append(np.full(18,np.nan));valid.append(False);mask.append(None);continue
        views=[keys.index(k)for k in pair]
        metrics=[observed[k]['metrics'] for k in pair]
        heights=[np.log1p(q['height'])for q in metrics]
        overflow=[max(0,m['page_width']/observed[k]['width']-1) for m,k in zip(metrics,pair)]
        hidden=[(m['clipped']+m['overflow'])/max(1,m['visible']) for m in metrics]
        empty=[int(len(m['text'])<20 and m['top']==0 and m['images']==0)for m in metrics]
        broken=[m['broken']/max(1,m['images']) for m in metrics]
        integrity=-(np.mean(broken)+np.mean(empty)+np.mean(hidden)+np.mean(np.clip(overflow,0,1)))
        matched=relevance[name][views].mean(0)
        wrong=relevance[alternate[name]][views].mean(0)
        features0=[*value[views],*matched,*wrong,integrity,
                   -np.mean(hidden),-np.mean(broken),-np.mean(overflow),
                   np.mean([np.log1p(m['links'])for m in metrics]),np.mean(heights),
                   np.mean([np.log1p(m['styles'])for m in metrics]),np.mean([np.log1p(m['hues'])for m in metrics]),
                   np.mean([np.log1p(len(m['text']))for m in metrics]),np.mean([np.log1p(m['images'])for m in metrics])]
        assert len(features0)==18
        rows.append(np.array(features0))
        valid.append(True)
        mask.append(style[views].mean(0))
    x=np.array(rows)
    complete=np.array(valid)
    x[~complete]=np.nanmean(x,0)
    # Normalize over the design pool without knowing votes, then contrast alternatives within client.
    z=normalize(x).clip(-3,3)
    central=np.zeros(len(jobs))
    for label,idx in indices.items():
        keep=[i for i in idx if valid[i]]
        if len(keep)>1:
            vectors=unit(np.array([mask[i] for i in keep]))
            central[keep]=(vectors@vectors.T).sum(1)-1
    craft=.6*z[:,0]+.4*z[:,1]
    content=.7*z[:,2]+.3*z[:,3]
    textmatch=z[:,4]
    fit=.6*content+.4*textmatch
    wrong=.6*(.7*z[:,5]+.3*z[:,6])+.4*z[:,7]
    behavior=z[:,8]
    choice=.5*craft+.3*fit+.2*behavior
    tracks=dict(primary=choice,craft=craft,fit=fit,integrity=behavior,convention=central,
                 desktop=z[:,0],phone=z[:,1],visual_link=content,copy=textmatch,
                 wrong_brief=.5*craft+.3*wrong+.2*behavior,no_brief=.5*craft+.2*behavior,
                 no_structure=.5*craft+.3*fit,behavior_only=z[:,9:12].mean(1))
    for i,job in enumerate(jobs):
        fields[job]=dict(valid=bool(complete[i]),signals={k:float(v[i])for k,v in tracks.items()},
                     vector=np.delete(z[i],[5,6,7]).tolist(),views=folder['rows'][job])
    return fields,dict(count=len(fields),valid=int(complete.sum()),transfer=comparison)
def produce(tag):
    observations,info=build(tag)
    dest=P/('observations'+tag+'.json')
    put(dest,observations)
    put(ROOT/('jobs'+tag+'.json'),dict(data=sha(dest),facts=info,code=sha(ROOT/'job_view.py'),input=sha(ROOT/('signals'+tag+'.json'))))
    print(info,flush=True)
if __name__=='__main__':
    assert __debug__
    for source in sys.argv[1:]:produce({'original':'','review':'-review'}[source])
