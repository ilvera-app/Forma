"""Data-independent input binding. No label, task identity, SQL answer or execution access."""
import re,math,hashlib,unicodedata,time,sys,os
from collections import Counter,defaultdict
from functools import lru_cache
import numpy as np
from source import D,RAW,sha,load,json
from partition import norm,put
def path_for(split):return RAW/(split+'-spans')

def tokens(text):
    return [(v.group(0).lower(),v.start(),v.end())for v in re.finditer(r'\w+|[^\w\s]',text)] or [('',0,0)]

@lru_cache(maxsize=60000)
def shape(token):
    t=norm(token)
    w=token
    if not t:return token
    if t.isdecimal():return '#'+str(min(len(t),5))
    return t

@lru_cache(maxsize=60000)
def code(token):
    # Shared prefixes and suffixes, with no keyword or desired action dictionary.
    s=shape(token)
    return [int.from_bytes(hashlib.blake2s(p.encode('utf8'),digest_size=4).digest(),'little')%2048+1 for p in (s[:3],s[-3:])]

@lru_cache(maxsize=60000)
def trigrams(token):
    if not token:return set()
    t='^'+token+'$'
    return set(t[i:i+3]for i in range(len(t)-2))

def lex(token,vocab):return [vocab.get(shape(token),1),*code(token)]

def kinds(s):
    return [float(s.isdigit()),float(s.isalnum()),float(s.isalpha()),float(any(x.isdigit() for x in s)),
            math.log1p(len(s)),float(not s.isalnum())]

def shape_fields(terms,qseq):
    terms=[t for t in terms if t.isalnum()]
    hset=set(terms); qwords=set(qseq)
    shared=hset&qwords
    h=''.join(terms)
    full=h in ''.join(qseq) and len(h)>0
    return [math.log1p(len(terms)),math.log1p(len(h)),len(shared),len(shared)/max(len(hset),1),
            float(full),len(hset)/max(len(terms),1)]

def offered(request,tok,table):
    # Coordinates map the normalized match back to the original words, even with punctuation.
    q=[]
    owner=[]
    boundary=set()
    for j,(t,a,b) in enumerate(tok):
        w=norm(t)
        boundary.add(len(q))
        q.extend(w)
        owner.extend([j]*len(w))
    boundary.add(len(q))
    normalized=''.join(q)
    records=[]
    for c in range(len(table['header'])):
        values={}
        for row in table['rows']:
            v=row[c]
            name=str(v).lower()
            if name in values:values[name][1]+=1
            else:values[name]=[v,1]
        if table['types'][c]=='real':
            for match in re.finditer(r'[-+]?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?',request):
                literal=match[0].lower()
                values.setdefault(literal,[literal,0])
        else:
            for name in list(values):
                val=norm(name)
                at=normalized.find(val)
                if val and at>=0:
                    fragment=request[tok[owner[at]][1]:tok[owner[at+len(val)-1]][2]]
                    if norm(fragment)==val:
                        values.setdefault(fragment.lower(),[fragment,0])
        for name,(v,freq) in sorted(values.items()):
            w=norm(name)
            if not w and name.strip() not in request.lower():continue
            if w:
                at=normalized.find(w)
                if at<0:continue
                choices=[]
                while at>=0:
                    either=at in boundary
                    far=at+len(w) in boundary
                    region=request[tok[owner[at]][1]:tok[owner[at+len(w)-1]][2]].lower()
                    choices.append((int(name==region),int(either)+int(far),-at))
                    at=normalized.find(w,at+1)
                exact,edges,origin=max(choices)
                a=-origin
                b=a+len(w)
                first,last=owner[a],owner[b-1]
                occurs=len(choices)
            else:
                first=last=next((k for k,(t,a,b) in enumerate(tok) if t==name),0)
                a=b=0
                exact=0;edges=0;occurs=0
            records.append(dict(col=c,v=v,first=first,last=last,count=freq,normalized=w,
                                start=a,end=b,exact=exact,edges=edges,occurs=occurs))
    return records

def inputs(request,table,vocab):
    tok=tokens(request)
    qtext=[s for s,a,b in tok]
    normal=[norm(s) for s in qtext]
    m=len(tok)
    headers=table['header']
    columns=len(headers)
    assert 0<columns and 0<m
    htext=[[s for s,a,b in tokens(name)] for name in headers]
    hpieces=[set(s) for s in htext]
    bank=offered(request,tok,table)
    qwords=[]; hwords=[]; span=[]; addr=[]; cell=[]; hsize=[]
    edge=np.zeros((columns,m,12),dtype='f')
    group=defaultdict(list)
    for i,words in enumerate(htext):
        hwords.extend(lex(w,vocab) for w in words)
        hsize.append(len(words))
        terms=[norm(w) for w in words if norm(w)]
        complete=''.join(terms)
        for j,t in enumerate(normal):
            if not t:continue
            ext=trigrams(t)
            approx=max((len(ext&trigrams(s))/max(1,len(ext|trigrams(s)))for s in terms),default=0.)
            edge[i,j,:6]=[float(t in hpieces[i]),float(complete==t),float(t in complete),
                          float(bool(complete)and complete in t),float(shape(qtext[j]) in {shape(s) for s in terms}),approx]
    if bank:
        entries=Counter(b['normalized'] for b in bank)
        for i,k in enumerate(bank):
            start,last=k['first'],k['last']
            width=last-start+1
            c=k['col']
            group[c].append(k)
            e=edge[c,start:last+1]
            e[:,6]=1
            e[:,7]=np.maximum(e[:,7],k['exact'])
            e[:,8]=np.maximum(e[:,8],k['edges']/2)
            e[:,9]=np.maximum(e[:,9],math.log1p(len(k['normalized'])))
            edge[c,start,10]=edge[c,last,11]=1
    for i,k in enumerate(bank):
        start,last=k['first'],k['last']
        width=last-start+1
        c=k['col']
        contained=sum(x['start']<=k['start'] and x['end']>=k['end'] and
                      x['end']-x['start']>len(k['normalized']) for x in bank)
        words=str(k['v']).lower()
        span.append([c,start,last])
        cell.append([k['exact'],k['edges']/2,math.log1p(k['occurs']),math.log1p(k['count']),
            k['count']/max(len(table['rows']),1),math.log1p(entries[k['normalized']]),float(bool(contained)),
            math.log1p(contained),math.log1p(width),width/m,len(k['normalized'])/max(len(request),1),
            start/m,(m-1-last)/m,float(start==0),float(last==m-1),float(words in request.lower()),
            *kinds(words),float(table['types'][c]=='real'),math.log1p(len(group[c]))])
    for c,s in enumerate(htext):
        sec=group[c]
        addr.append([float(table['types'][c]=='real'),math.log1p(len(table['rows'])),
                     *shape_fields(s,normal),math.log1p(len(sec)),float(bool(sec)),
                     max((b['exact'] for b in sec),default=0),
                     max((b['edges']/2 for b in sec),default=0),
                     math.log1p(max((len(b['normalized'])for b in sec),default=0))])
    hdr=Counter(w for words in hpieces for w in words)
    qmeta=[]
    for j,(t,a,b) in enumerate(tok):
        word=request[a:b]
        qwords.append(lex(t,vocab))
        qmeta.append([*kinds(word),float(word.isupper()),float(word.istitle()),j/m,(m-j-1)/m,
                      float(j==0),float(j==m-1),math.log1p(hdr[t]),float(any(edge[:,j,6]))])
    return dict(qid=qwords,q=qmeta,hid=hwords,hlen=hsize,c=addr,edge=edge.reshape(-1,12),ptr=span,v=cell),[b['v']for b in bank]

def vocabulary():
    public=load(RAW/'train-public.json')
    tables=load(RAW/'train-relations.json')
    counts=Counter(shape(s) for t in public for s,_,_ in tokens(t['request']))
    counts.update(shape(s) for t in tables.values() for h in t['header'] for s,_,_ in tokens(h))
    result={w:i+2 for i,(w,n) in enumerate(sorted(counts.items(),key=lambda z:(-z[1],z[0]))[:16000]) if n>=3}
    put(RAW/'vocab.json',result)
    return result

FIELDS=dict(qid=(3,'i'),q=(14,'f'),hid=(3,'i'),hlen=(1,'i'),c=(13,'f'),edge=(12,'f'),ptr=(3,'i'),v=(24,'f'))

def prepare(split,words):
    start=time.perf_counter()
    meta=load(D/'partition.json')[split]
    for name in ('public','relations'):
        filename=f'{split}-{name}.json'
        assert sha(RAW/filename)==meta['hashes'][filename]
    offered_rows=load(RAW/(split+'-public.json'))
    tables=load(RAW/(split+'-relations.json'))
    root=path_for(split)
    root.mkdir(exist_ok=True)
    stats=[]
    values=[]
    hist=Counter()
    # Append blocks to scratch files. The final output remains immutable across replays.
    handles={k:(root/(k+'.partial')).open('wb') for k in FIELDS}
    try:
        for i,row in enumerate(offered_rows):
            feat,bank=inputs(row['request'],tables[row['table']],words)
            values.append(bank)
            sizes=[]
            for key,(width,dtype) in FIELDS.items():
                a=np.asarray(feat[key],dtype=dtype).reshape(-1,width)
                handles[key].write(a.tobytes())
                sizes.append(len(a))
            stats.append(sizes)
            hist['empty']+=not len(bank)
            hist['large']+=len(bank)>40
            hist['cells']+=len(bank)
            if i%5000==0:print(split,i,round(time.perf_counter()-start,1),flush=True)
    finally:
        for f in handles.values():f.close()
    counts=np.array(stats,dtype=int)
    rec={}
    for i,key in enumerate(FIELDS):
        f=root/(key+'.bin')
        temp=root/(key+'.partial')
        if f.exists():
            assert sha(f)==sha(temp)
            temp.unlink()
        else:temp.replace(f)
        rec[key]=sha(f)
    put(root/'values.json',values)
    put(root/'sizes.json',stats)
    report=dict(views=rec,values=sha(root/'values.json'),sizes=sha(root/'sizes.json'),vocabulary=sha(RAW/'vocab.json'),
             method=sha(D/'ground.py'),cases=len(stats),measurements=hist,
             max_width=dict(zip(FIELDS,counts.max(0).tolist())),totals=dict(zip(FIELDS,counts.sum(0).tolist())))
    put(root/'manifest.json',report)
    print(split,hist,report['max_width'],round(time.perf_counter()-start,1),flush=True)
if __name__=='__main__':
    assert __debug__
    w=vocabulary()
    print('vocabulary',len(w),flush=True)
    for name in sys.argv[1:] or ['train','dev']:
        prepare(name,w)
