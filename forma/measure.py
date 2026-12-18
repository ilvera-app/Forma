"""Portable text measurements from intent/grounding/current. No grade or retrieval API."""
import re
from collections import Counter
import numpy as np

def normalize(x):
    return np.stack((x,x/(x.max(axis=0)+1e-8)),axis=-1).reshape(len(x),-1)

def order(scores):
    return np.argsort(-scores,kind='stable')

def sanitize(t):
    return re.sub(r'https?://\S+|#\d+|\b[0-9a-f]{12,}\b',' ',t,flags=re.I)

word=re.compile(r'[a-zA-Z_][a-zA-Z_0-9]{1,100}')
decl=re.compile(r'\b(?:class|def|fn|func|function|trait|enum|interface|struct|module|namespace|type)\s+([A-Za-z_][A-Za-z0-9_]*)')
parts=re.compile(r'[A-Z]+(?=[A-Z][a-z]|[^a-zA-Z]|$)|[A-Z]?[a-z]+|[0-9]+')
def terms(s):
    # Raw terms preserve exact identifiers. Parts allow language/code overlap.
    counts=Counter(word.findall(s))
    out=Counter()
    for token,count in counts.items():
        low=token.lower()
        out[low]+=count
        if '_' in token or not token.islower():
            for t in parts.findall(token):
                if len(t)>1 and t.lower()!=low:out[t.lower()]+=count
    return out


def shortlist(x):
    ids=set()
    for col,n in [(17,32),(19,12),(23,16),(0,14),(6,10),(12,10),(13,8)]:
        ids.update(int(i) for i in order(x[:,col])[:n] if x[i,col]>0)
    if len(ids)<10:ids.update(order(x[:,17])[:10].tolist())
    return sorted(ids)

identifier=re.compile(r'[A-Za-z_][\w]{1,120}',re.ASCII)
words0=re.compile(r'[A-Za-z_][A-Za-z_0-9]{1,120}')
syntax=re.compile(r'(?:^|\n)[ \t]*(?:(?:public|static|private|internal|async|export|protected|final|abstract|override|const|pub|extern|inline|virtual|default)\s+)*(?:(?:def|class|function|fn|func|struct|interface|enum|trait|type|module|void|bool|int|string|var|let)\s+|[\w<>:\[\],]+\s+)(\w+)')
def groups(text):
    raw=words0.findall(text)
    title=set(words0.findall(text.strip().split('\n')[0]))
    quoted=set(words0.findall(' '.join(re.findall(r'`([^`\n]{1,140})`',text))))
    specific={w for w in raw if '_' in w or not w.islower() or len(w)>9}
    calls=set(re.findall(r'([A-Za-z_]\w+)\s*\(',text))
    sequence=set(zip(raw,raw[1:]))
    return raw,[title,quoted,specific,calls,set(raw)],sequence

def analyze(query,files,contents):
    raw,subsets,seq=groups(sanitize(query))
    qcount=Counter(raw)
    vocab=set(raw)
    docs=[]
    freq=Counter()
    for path,s in zip(files,contents):
        matches=words0.findall(s)
        relevant=[w for w in matches if w in vocab]
        counts=Counter(relevant)
        freq.update(counts.keys())
        declarations=set(syntax.findall(s)) & vocab
        bigrams=seq.intersection(zip(matches,matches[1:]))
        names=words0.findall(path)
        basename=path.rsplit('/',1)[-1].split('.')[0].lower()
        windows=[]
        if counts:
            # Consecutive 80-identifier passages, stride 40. Retain only token positions that match.
            runs={}
            for pos,w in enumerate(matches):
                if w in vocab:
                    k=pos//40
                    runs.setdefault(k,set()).add(w)
            windows=[v|runs.get(k+1,set()) for k,v in runs.items()]
        docs.append((counts,declarations,bigrams,names,basename,windows,len(matches),s[:512]))
    n=len(files)
    weights={w:float(np.log((n+1)/(freq[w]+.5)))*np.log1p(qcount[w]) for w in vocab}
    def total(ws):return sum(weights[w] for w in sorted(ws))
    values=[]
    for path,(counts,defs,pairs,names,base,windows,length,start) in zip(files,docs):
        path_words={k.lower() for k in names}
        low=path.lower()
        vec=[len(counts),len(defs),len(pairs),len(names),len(base),len(windows),np.log1p(length),
             max([0]+[weights[w] for w in defs]),sum(weights[a]+weights[b] for a,b in sorted(pairs)),
             len(set(names)&set(counts)),('generated' in start.lower()),len(path),
             low.count('/'),int('/test' in '/'+low or 'test' in base or 'spec' in base),
             int('/doc' in '/'+low or 'example' in low),int(low.endswith(('.md','.rst','.txt','.html','.json','.xml','.yaml','.yml','.ini','.csv','.po')))]
        for subset in subsets:
            shared=subset.intersection(counts)
            d=subset.intersection(defs)
            vec.extend([len(shared),total(shared),total(d),len(d),
                sum(weights[w]*np.log1p(counts[w]) for w in sorted(shared)),
                sum(w.lower()==base for w in subset),sum(w.lower() in path_words for w in subset),
                max((total(v & subset) for v in windows),default=0)])
        values.append(vec)
    val=np.array(values,dtype='f')
    assert np.isfinite(val).all()
    return normalize(val)
