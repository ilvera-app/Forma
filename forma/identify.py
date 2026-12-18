"""Learn which named participant is described. No inferred intent grants permission."""
from __future__ import annotations
import re,math
from collections import Counter
import numpy as np
from .paths import key,require
from .apprentice import Forest


def tokens(s):
    return re.findall("[a-z]+|[0-9]+",s.lower())


def norm(x):
    return x/np.maximum(np.linalg.norm(x,axis=1,keepdims=True),1.e-7)


def cosine(a,b):
    return norm(a)@norm(b).T


def sparse_lexical(names,queries,kind):
    from sklearn.feature_extraction.text import TfidfVectorizer
    kwargs=dict(analyzer="char_wb",ngram_range=(2,4)) if kind=="parts"else dict(token_pattern=r"\b\w+\b")
    vector=TfidfVectorizer(sublinear_tf=True,dtype=np.float32,**kwargs)
    known=vector.fit_transform(names)
    return (vector.transform(queries)@known.T).toarray()


def compare(names,docs,name_vectors,doc_vectors):
    """Candidate statistics use descriptions under consideration and symbol names only."""
    a=[" ".join(tokens(t))for t in names]
    b=[" ".join(tokens(t))for t in docs]
    x=cosine(doc_vectors,name_vectors)
    now=name_vectors.mean(0)
    y=cosine(doc_vectors-now,name_vectors-now)
    parts=sparse_lexical(a,b,"parts")
    exact=sparse_lexical(a,b,"words")
    left=sparse_lexical(a,[" ".join(t.split()[:6])for t in b],"parts")
    features=[]
    def column(v):
        features.append(np.broadcast_to(np.asarray(v,dtype="f"),x.shape))
    for sim in (x,y,parts,exact,left):
        column(sim)
        column(sim-sim.max(axis=1,keepdims=True))
        column((sim-sim.mean(axis=1,keepdims=True))/np.maximum(.03,sim.std(axis=1,keepdims=True)))
    name_parts=[t.split()for t in a]
    doc_parts=[t.split()for t in b]
    df=Counter(w for t in name_parts for w in set(t))
    length=np.array([max(1,len(t))for t in name_parts])
    column(length);column(np.array([len(t)for t in doc_parts])[:,None])
    column([len(t)for t in a])
    for width in (0,4):
        facts=[]
        for t in doc_parts:
            words=[w[:width] if width else w for w in t]
            positions={w:i for i,w in reversed(list(enumerate(words)))}
            row=[]
            for item in name_parts:
                sides=[w[:width]if width else w for w in item]
                ids=[positions.get(w,999)for w in sides]
                matches=sum(v<999 for v in ids)
                row.append([matches,matches/max(1,len(item)),min(ids or [999])<4,
                   sum((len(w)**.5)/(1+v)for w,v in zip(item,ids)if v<999),
                   sum(1/df[w]for w,v in zip(item,ids)if v<999),int(matches>1 and sorted(ids)==ids),
                   bool(ids and ids[0]<999),bool(ids and ids[-1]<999)])
            facts.append(row)
        features.extend(np.asarray(facts,dtype="f").transpose(2,0,1))
    planes=np.stack(features,axis=2)
    return planes,dict(lexical=exact,encoder=x,blend=(x+parts+exact)/3)


def rank(names,docs,name_vectors,doc_vectors,learner):
    h,scores=compare(names,docs,name_vectors,doc_vectors)
    scores["learned"]=learner.predict_proba(h.reshape(-1,h.shape[-1]))[:,1].reshape(h.shape[:2])
    return scores


def identify(description,names,learner):
    """Return a provisional ranking from a real string without access to any study answer."""
    from .transfer import phrase
    require(1<len(names)<=500 and len(set(names))==len(names),"Distinct candidates required")
    vs=np.array([phrase(t.strip("_").replace("_"," "))for t in names])
    readings=rank(names,[description],vs,np.array([phrase(description)]),learner)
    order=np.argsort(-readings["learned"][0],kind="stable")
    return dict(possible=[dict(name=names[i],score=float(readings["learned"][0,i]))for i in order],
                source=key(description),permission=None,unresolved=True)
