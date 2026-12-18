"""Candidate-only statistics. No other request or grade is used for a query."""
import re
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer,CountVectorizer
from sklearn.preprocessing import normalize

def lex(text):
    text=re.sub(r'([a-z0-9])([A-Z])',r'\1 \2',text)
    return ' '.join(re.findall(r'[a-z][a-z0-9]+|\d+(?:\.\d+)*',text.lower()))
def sources(row):
    lines=row['patch'].splitlines()
    path=' '.join(s for s in lines if s.startswith('+++ ') or s.startswith('--- '))
    edit=' '.join(s for s in lines if s[:1] in ('+','-') and not s.startswith(('+++','---')))
    return [lex(s) for s in (row['patch'],path,edit,row['fail'],row['tests'],row['passing'])]

def product(a,b):return (a@b.T).toarray()
def views(bank,queries,chars=False):
    bank=[v or 'emptymarker' for v in bank]
    vec=CountVectorizer(token_pattern=r'(?u)\b\w+\b',dtype=np.float32)
    d=vec.fit_transform(bank);q=vec.transform(queries)
    b=d.sign();u=q.sign()
    n=d.shape[0]
    freq=b.sum(axis=0).A1
    idf=np.log((n+.5)/(freq+.5))+1
    weights=np.log((n+1)/(freq+.5))
    norm=d.sum(axis=1).A1
    adj=1.5*(.25+.75*norm/max(norm.mean(),1e-8))
    bm=d.copy()
    bm.data=2.5*bm.data/(bm.data+np.repeat(adj,np.diff(bm.indptr)))
    scores=product(q.multiply(weights),bm)
    cos=product(normalize(q.multiply(idf)),normalize(d.multiply(idf)))
    share=product(u.multiply(idf),b)
    overlap=product(u,b)
    rare=product(u.multiply(weights**2),b)
    qnorm=u.multiply(idf).sum(axis=1).A1[:,None]
    dnorm=b.multiply(idf).sum(axis=1).A1[None,:]
    metrics=[cos,scores,share/(1e-6+qnorm),share/(1e-6+dnorm),overlap,rare]
    if chars:
        v=TfidfVectorizer(analyzer='char_wb',ngram_range=(3,5),sublinear_tf=True,dtype=np.float32)
        a=v.fit_transform(bank)
        metrics.append(product(v.transform(queries),a))
    out=[]
    for s in metrics:
        out.extend([s,s/(s.max(1,keepdims=True)+1e-6)])
    return np.stack(out,2).astype('float32')

def make(bank,requests=None,extended=True):
    cols=list(zip(*(sources(row) for row in bank)))
    queries=[lex(s) for s in (requests if requests is not None else [r['q'] for r in bank])]
    core=[views(cols[j],queries,j==0) for j in range(3)]
    result={'code':np.concatenate(core,2)}
    if extended:
        for i,k in enumerate(('fail','tests','passing'),3):
            result[k]=views(cols[i],queries)
    return result

def baseline(feats):
    c=feats['code']
    base=dict(cosine=c[:,:,0],bm25=c[:,:,2],char=c[:,:,12])
    from scipy.stats import rankdata
    base['rank_mean']=sum(rankdata(m,axis=1) for m in base.values())
    return base
