"""Contrast early content with the whole request and close neighbors in the candidate set."""
import numpy as np
from collections import Counter
from . import identify as r

def roots(words):
    result=[]
    for word in words:
        for suff in ("ation","ing","ies","ed","es","s"):
            if word.endswith(suff)and len(word)>len(suff)+2:
                word=word[:-len(suff)]+("y"if suff=="ies"else "")
                break
        result.append(word)
    return result

def features(names,docs,nv,tv):
    h,controls=r.compare(names,docs,nv,tv)
    a=[roots(r.tokens(n)) for n in names]
    b=[roots(r.tokens(d)) for d in docs]
    views=[]
    def add(x):
        x=np.broadcast_to(np.asarray(x,dtype="f"),h.shape[:2])
        views.append(x)
    def relative(x):
        add(x)
        add(x-x.max(1,keepdims=True))
        add((x-x.mean(1,keepdims=True))/np.maximum(.05,x.std(1,keepdims=True)))
    near=r.cosine(nv,nv)
    np.fill_diagonal(near,-2)
    others=np.argsort(-near)[:,:5]
    for k in (0,3,6,9,12):
        x=h[:,:,k]
        add(x-x[:,others].max(2))
        add(x-x[:,others].mean(2))
        add(x==x.max(1,keepdims=True))
    add([len(n)for n in a])
    add([sum(map(len,n))for n in a])
    for width in (1,3,8,64):
        aa=[" ".join(z)for z in a]
        bb=[" ".join(z[:width])for z in b]
        for kind in ("parts","words"):
            relative(r.sparse_lexical(aa,bb,kind))
    counts=Counter(w for words in a for w in set(words))
    def row(words):
        pos={w:j for j,w in reversed(list(enumerate(words)))}
        def score(item):
            ids=[pos.get(w,999)for w in item]or [999]
            found=[(1+p)**(-.7)if p<999 else 0. for p in ids]
            return [found[0],found[-1],sum(found),max(found),min(found),sum(found)/len(ids),
                    sum(f/counts[w]for f,w in zip(found,item)),float(ids==sorted(ids)and max(ids)<999)]
        return [score(n)for n in a]
    for v in np.asarray([row(words)for words in b],dtype="f").transpose(2,0,1):relative(v)
    # Even rows see only the short request. Odd rows can also attend to the earlier clause.
    raw=np.concatenate((h,np.stack(views,2)),2)
    head=np.repeat(raw[::2],2,axis=0)
    return np.concatenate([raw,head,raw[:,:,:15]-head[:,:,:15]],2),h,controls

def paired(scores):
    out=scores.copy()
    out[1::2]=(scores[::2]+scores[1::2])*.5
    return out
