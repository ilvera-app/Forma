"""Shallow controls for role and operation recovery. No database or example ID features."""
from sensing import *
from labels import get,OPS
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

def shallow(cases,catalogs):
    features=[]
    offsets=[0]
    heuristic=[]
    for row in cases:
        words=set(tokenize(row['request']))
        doc=catalogs[row['catalog']]
        fields=schema_view(doc)
        central=graph(doc).sum(1)
        title=[set(x['name'])for x in fields]
        attributes=[set(itertools.chain(*x['fields']))for x in fields]
        tf=Counter(w for t in title for w in t)
        af=Counter(w for t in attributes for w in t)
        order=[]
        for i,v in enumerate(fields):
            x=[math.log1p(len(fields)),math.log1p(len(words)),math.log1p(len(v['fields'])),math.log1p(float(central[i]))]
            for group,freq in ((title[i],tf),(attributes[i],af)):
                active=group&words
                values=[max((affinity(w,u)for w in words),default=0.)for u in group]
                x.extend([len(active),len(active)/max(1,len(group)),len(active)/len(words),
                         sum(1/freq[w]for w in sorted(active)),sum(freq[w]==1 for w in active),
                         max(values,default=0.),math.fsum(values)/max(1,len(group))])
            matches=sum(1/tf[w]for w in sorted(words&title[i]))
            secondary=sum(1/af[w]for w in sorted(words&attributes[i]))
            order.append(2*matches+secondary+.001*float(central[i]))
            features.append(x)
        heuristic.append(sorted(range(len(order)),key=lambda j:-order[j]))
        offsets.append(len(features))
    return np.asarray(features),offsets,heuristic

def proposed(selected,flags,p=None):
    assert selected and len(flags)==len(OPS)
    return dict(tables=sorted(map(int,selected)),ops=list(map(int,flags)),exclusion=p)

def run(split):
    assert split in ('dev','test')
    fit,db=inputs('fit')
    pairs=[(x,y)for x,y in zip(fit,get('fit'),strict=True)if y is not None]
    cases,labels=zip(*pairs)
    query,catalog=inputs(split)
    y=np.array([v['ops'] for v in labels])
    f,off,_=shallow(cases,db)
    target=np.concatenate([np.isin(np.arange(off[i+1]-off[i]),row['tables'])for i,row in enumerate(labels)])
    train=make_pipeline(StandardScaler(),LogisticRegression(C=1.,max_iter=400,tol=1.e-6))
    train.fit(f,target)
    p,idx,order=shallow(query,catalog)
    proba=train.predict_proba(p)[:,1]
    sentences=lambda rs:[norm(z['request'])for z in rs]
    sensor=TfidfVectorizer(ngram_range=(1,2),min_df=2,token_pattern=r'(?u)\b\w+\b',sublinear_tf=True)
    words=sensor.fit_transform(sentences(cases))
    prompts=sensor.transform(sentences(query))
    closest=np.asarray((prompts@words.T).argmax(axis=1)).reshape(-1)
    post=[]
    for col in y.T:
        classifier=LogisticRegression(C=12.,max_iter=400,tol=1.e-5,solver='liblinear',random_state=118)
        classifier.fit(words,col)
        post.append(classifier.predict_proba(prompts)[:,1])
    post=np.stack(post,axis=1)
    common=Counter(tuple(row)for row in y).most_common(1)[0][0]
    result={'lexical':[],'nearest':[],'linear':[]}
    for i,ranking in enumerate(order):
        result['lexical'].append(proposed(ranking[:1],common))
        neighbor=labels[closest[i]]
        result['nearest'].append(proposed(ranking[:len(neighbor['tables'])],neighbor['ops']))
        scores=proba[idx[i]:idx[i+1]]
        choices=np.flatnonzero(scores>=.5).tolist() or [int(scores.argmax())]
        result['linear'].append(proposed(choices,post[i]>=.5,float(post[i,-1])))
    return result
