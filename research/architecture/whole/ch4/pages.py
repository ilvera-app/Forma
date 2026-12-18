"""Cross-fit pairwise preferences. No model selection or metrics here."""
from supply import *
import numpy as np,csv,math
from urllib.parse import urlparse
from collections import Counter
from scipy.special import expit
from scipy.spatial.distance import cdist
D=CACHE/'calista'
def norm(x):return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1e-10)
def scale(x):return (x-x.mean())/max(x.std(),.00001)
def kernel(x,base):
    z=x-x[base].mean(0)
    return z@z.T/np.mean((z[base]**2).sum(1))

def visual():
    archive=CACHE/'visual-pages.npz'
    assert sha(archive)==load(ROOT/'visual-pages.json')['cache']
    raw=np.load(archive)
    keys=raw['ids'].tolist()
    images=raw['signals'].astype('d')
    rgb=raw['rgb'].reshape(len(keys),-1)/255.
    sites=[keys.index(f'sites/{j}.png') for j in range(100)]
    scores={}
    for file in ('train_means_list.csv','test_list.csv'):
        with (D/'ratings'/file).open() as f:
            for row in csv.DictReader(f):
                key=keys.index(row['image'][1:].replace('_resized/','/'))
                assert key not in scores
                scores[key]=float(row['mean_score'])
    assert len(scores)==398
    rid=list(scores)
    rgb_l2=cdist(rgb[rid],rgb[sites])/math.sqrt(rgb.shape[1])
    cos=norm(images[rid,0])@norm(images[sites,0]).T
    keep=[key for j,key in enumerate(rid) if rgb_l2[j].min()>=.045 and cos[j].max()<=.985]
    labels=scale(np.array([scores[key] for key in keep]))
    assert len(keep)>340
    assert min(cdist(rgb[sites],rgb[sites])[np.triu_indices(100,1)])>0
    view=sum(kernel(images[:,j],keep)*w for j,w in enumerate((.3,.22,.20,.14,.14)))
    small=kernel(rgb,keep)
    def transfer(k):
        source=k[np.ix_(keep,keep)]
        eye=np.eye(len(keep))
        inv=np.linalg.inv(source+.35*eye)
        b=inv@labels
        loo=labels-b/np.diag(inv)
        a=k[np.ix_(sites,keep)]@b
        return a/loo.std(),float(np.corrcoef(loo,labels)[0,1])
    shared,deep=transfer(view)
    rawscore,coarse=transfer(small)
    hosts={}
    for k,obj in load(D/'sites/website_data.json').items():
        host=urlparse(k).hostname.removeprefix('www.')
        parts=host.split('.')
        base='.'.join(parts[-(3 if len(parts)>=3 and parts[-2] in ('co','org','com','ac','net') and len(parts[-1])==2 else 2):])
        hosts[int(obj['idInDataset'])]=base
    assert len(hosts)==100 and set(hosts)==set(range(100))
    groups=np.array([bucket(hosts[i],2) for i in range(100)])
    report=dict(count=len(keep),excluded=len(scores)-len(keep),sites_per_group=np.bincount(groups).tolist(),
                visual_corr=deep,thumbnail_corr=coarse,distinct_domains=len(set(hosts.values())),
                nearest_pixel=float(rgb_l2.min()),nearest_feature=float(cos.max()))
    return (view[np.ix_(sites,sites)],small[np.ix_(sites,sites)],shared,rawscore,groups),report
def bucket(s,n):return int(hashbytes(('calista-3431:'+s).encode())[:10],16)%n

def sessions():
    people={}
    aggregate=Counter()
    first=Counter()
    repeat=nonrepeat=unanswered=blanks=0
    source=load(D/'votes/votesessions.json')
    for s in source:
        if not s['acc']:continue
        sid=hashbytes(json.dumps(s['_id'],sort_keys=True).encode())
        assert sid not in people and len(s['vot'])==32
        seq=[]
        seen={}
        for vote in s['vot']:
            i,j,y=(int(vote[k]) for k in ('imL','imR','imC'))
            assert i!=j and min(i,j)>=0 and max(i,j)<100 and y in (i,j,-1)
            pair=tuple(sorted((i,j)))
            key=(y,i+j-y)
            if y>=0:aggregate[key]+=1
            else:blanks+=1
            if pair in seen:
                repeat+=1
                nonrepeat+=int(seen[pair]!=y)
                continue
            seen[pair]=y
            if y==-1:
                unanswered+=1
                continue
            first[key]+=1
            seq.append((*pair,int(y==pair[0])))
        people[sid]=np.array(seq,dtype=int)
    reference=Counter()
    for rec in load(D/'votes/comparisons.json'):
        i,j=int(rec['im1']),int(rec['im2'])
        assert rec['t']==rec['w1']+rec['w2']
        reference[i,j]=int(rec['w1'])
        reference[j,i]=int(rec['w2'])
    def offcount(c):return sum((c-reference).values())+sum((reference-c).values())
    stats=dict(all=len(source),accepted=len(people),raw=sum(aggregate.values()),unique=sum(first.values()),
             repeat=repeat,changed=nonrepeat,publication=sum(reference.values()),blank_all=blanks,blank_first=unanswered,
             distance_to_published=dict(raw=offcount(aggregate),unique=offcount(first)))
    return people,stats

def root(K,train):
    # Center on comparison training sites. Retain the full positive subspace.
    r=K[train].mean(axis=0)
    centered=K-r[:,None]-r[None,:]+r[train].mean()
    val,vec=np.linalg.eigh(centered)
    return (vec*np.sqrt(np.maximum(val,0)))/np.sqrt(np.mean(np.diag(centered)[train]))
def adjust(X,pairs,prior,v=.45):
    # Newton iterations for binary logit plus an isotropic Gaussian prior in feature space.
    if not len(pairs):return np.zeros(len(prior))
    a,b,y=pairs.T
    z=X[a]-X[b]
    u=prior[a]-prior[b]
    if len(y)<=X.shape[1]:
        kernel=z@z.T
        w=np.zeros(len(y))
        for _ in range(8):
            p=expit(u+kernel@w)
            d=p*(1-p)
            w-=np.linalg.solve(d[:,None]*kernel+np.eye(len(y))/v,w/v+p-y)
        return X@(z.T@w)
    w=np.zeros(z.shape[1])
    for _ in range(8):
        p=expit(u+z@w)
        d=p*(1-p)
        w-=np.linalg.solve((z.T*d)@z+np.eye(len(w))/v,w/v+z.T@(p-y))
    return X@w

def population(features,eligible,pairs,known):
    visual,rgb,common,crude,_=features
    eye=np.eye(len(common))
    deep=root(visual,eligible)
    low=root(rgb,eligible)
    position=np.hstack([deep*.92,low*.34])
    base=np.hstack([position,eye*.8]) if known else position
    prior=common*.6
    shared=prior+adjust(base,pairs,prior,.28)
    blank=adjust(base,pairs,np.zeros(100),.28)
    coarse=.6*crude+adjust(low,pairs,.6*crude,.28)
    closeness=-np.square(position).sum(1)
    left,right,actual=pairs.T
    wins=np.bincount(np.where(actual,left,right),minlength=100)
    total=np.bincount(np.r_[left,right],minlength=100)
    popularity=(wins+3)/(total+6)
    # A preference for or against the common factor is also a learnable direction.
    personal=np.c_[position,.55*common[:,None]]
    return dict(shared=shared,without_prior=blank,pixels=coarse,external=prior,convention=closeness,popularity=popularity),personal

def predict():
    info,meta=visual()
    data,counts=sessions()
    groups=info[-1]
    result=[]
    ids=sorted(data)
    for fold in range(5):
        test=[p for p in ids if bucket(p,5)==fold]
        others=[p for p in ids if p not in test]
        whole=np.concatenate([data[p] for p in others])
        assert not set(test).intersection(others)
        for held in range(2):
            def within(table,side):
                return (groups[table[:,:2]]==side).all(1)
            fit=whole[within(whole,1-held)]
            eligible=np.flatnonzero(groups!=held)
            assert all(i in eligible for i in fit[:,:2].ravel())
            engines=[population(info,eligible,fit,False),population(info,np.arange(100),whole,True)]
            for j,sid in enumerate(test):
                seq=data[sid]
                alt=data[test[(j+1)%len(test)]]
                assert len(test)>1
                for pos in np.flatnonzero(within(seq,held)):
                    a,b=seq[pos,:2]
                    seen=seq[:pos]
                    support=seen[within(seen,1-held)]
                    matched=alt[:pos][within(alt[:pos],1-held)]
                    assert not set([a,b]).intersection(support[:,:2].ravel())
                    out=dict(s=ids.index(sid),q=int(pos),a=int(a),b=int(b),support=len(support),other=len(matched),fold=fold)
                    for key,(scores,x) in zip(['novel','known'],engines):
                        prior=scores['shared']
                        own=prior+adjust(x,support,prior,.32)
                        rival=prior+adjust(x,matched,prior,.32)
                        z={**scores,'personal':own,'exchanged':rival}
                        out[key]={k:float(v[a]-v[b]) for k,v in z.items()}
                    result.append(out)
    assert len({(r['s'],r['q']) for r in result})==len(result)
    assert len(result)==sum((groups[t[:,0]]==groups[t[:,1]]).sum() for t in data.values())
    put(CACHE/'pages-predicted.json',result)
    report=dict(choices=len(result),sessions=counts,external=meta,digest=sha(CACHE/'pages-predicted.json'),lock=sha(ROOT/'pages-lock.json'))
    put(ROOT/'pages-coverage.json',report)
    print(report)
def lock():
    return dict(files={p.name:sha(p) for p in (ROOT/'pages.py',ROOT/'pages.md',ROOT/'page_score.py',ROOT/'visual-pages.json',D/'sources.json',ROOT.parent/'resampling.py')})
if __name__=='__main__':
    assert __debug__
    if sys.argv[1]=='visual':print(visual()[1])
    elif sys.argv[1]=='freeze':put(ROOT/'pages-lock.json',lock())
    elif sys.argv[1]=='predict':
        assert load(ROOT/'pages-lock.json')==lock()
        for key,x in load(D/'sources.json').items():assert sha(D/key)==x['digest']
        predict()
    else:raise ValueError(sys.argv[1])
