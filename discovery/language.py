"""Learn to verbalize executable intents, then teach an independent reader. No English lexicon."""
from forma.paths import *
from collections import Counter,defaultdict
import re,sys,tarfile,random,itertools,unicodedata,math
from functools import lru_cache

ROOT=STATE/"intervention"
CORPUS=ROOT/"wikirev.tar.bz2"
FOLDER=HOME/"results/intervention/language"
ARCHIVE="755c728ab188e364575705c8641f3fafd86fb089cb8b08e8c03f01832aae0881"
TOKEN=re.compile(r"\d+(?:[,.]\d+)*|[^\W\d_]+|[^\s]",re.UNICODE)


def token(s):return TOKEN.findall(unicodedata.normalize("NFKC",str(s)).casefold())


def number(x):
    try:v=float(str(x).strip().replace(",",""))
    except (ValueError,TypeError):return None
    return v if math.isfinite(v)else None


def normalize(s):
    v=number(s)
    if v is not None:return str(v)
    return " ".join(token(s))


def signature(plan):
    return (plan["sel"],plan["agg"],tuple(sorted((c,k,normalize(v))for c,k,v in plan["conds"])))


def run(table,plan):
    # Typed operations over table rows only. Never submit arbitrary SQL.
    sel,op,conds=plan["sel"],plan["agg"],plan["conds"]
    def hit(a,k,b):
        x,y=number(a),number(b)
        if x is None or y is None:x,y=normalize(a),normalize(b)
        return (x==y,x>y,x<y)[k]
    vals=[r[sel]for r in table["rows"]if all(hit(r[i],k,b)for i,k,b in conds)]
    if not vals:return None
    if op==3:return len(vals)
    if op==0:return sorted(normalize(a)for a in vals)
    arr=[number(v)for v in vals]
    if None in arr:
        if op in (4,5):return None
        arr=[normalize(v)for v in vals]
    if op==1:return max(arr)
    if op==2:return min(arr)
    if op==4:return sum(arr)
    if op==5:return sum(arr)/len(arr)
    raise ValueError(op)


def source(tag):
    require(sha(CORPUS)==ARCHIVE,"Dataset changed")
    with tarfile.open(CORPUS,"r:bz2")as t:
        tables={x["id"]:x for x in map(json.loads,t.extractfile(f"data/{tag}.tables.jsonl"))}
        rows=list(map(json.loads,t.extractfile(f"data/{tag}.jsonl")))
    return tables,rows


def split(table_id):return int(key(["language-1",table_id])[:8],16)%10


def verified(tables,items):
    for a in items:
        t=tables[a["table_id"]]
        p=a["sql"]
        try:
            if len(p["conds"])<=4 and run(t,p)is not None:yield a
        except (ValueError,IndexError,TypeError,KeyError):continue


def spans(words,term):
    n=len(term)
    if not n:return []
    return [(i,i+n)for i in range(len(words)-n+1)if words[i:i+n]==term]


def template(t,case):
    p=case["sql"]
    q=token(case["question"])
    if not 3<=len(q)<=60:return
    tags={}
    used=set()
    def assign(v,name):
        for a,b in spans(q,token(v)):
            if used.isdisjoint(range(a,b)):
                tags[a]=(b,name)
                used.update(range(a,b))
                return True
        return False
    # Match the most specific literal first. Preserve its association with its column and operator.
    seq=sorted(enumerate(p["conds"]),key=lambda x:-len(token(x[1][2])))
    if len({c for c,k,v in p["conds"]})!=len(seq):return
    for i,(_,_,v)in seq:
        if not assign(v,"@v"+str(i)):return
    explicit=assign(t["header"][p["sel"]],"@s")
    for i,(c,k,v)in enumerate(p["conds"]):assign(t["header"][c],"@c"+str(i))
    if not explicit:return
    out=[]
    j=0
    while j<len(q):
        if j in tags:
            j,s=tags[j]
            out.append(s)
        else:
            if q[j].isdigit():return
            out.append(q[j]);j+=1
    # Only motifs repeated across unrelated tables enter the speaker.
    return tuple(out)


def form(p):return (p["agg"],tuple(k for c,k,v in p["conds"]))


def learn(tables,seed):
    pool=defaultdict(Counter)
    examples=0
    for row in seed:
        words=template(tables[row["table_id"]],row)
        if words:
            pool[form(row["sql"])][words]+=1
            examples+=1
    recipes={}
    for k,v in pool.items():
        recipes[k]=[(w,n)for w,n in v.most_common(160)if n>=2]
    return recipes,examples


def render(t,p,words):
    values={"@s":t["header"][p["sel"]]}
    for i,(c,k,v)in enumerate(p["conds"]):
        values["@v"+str(i)]=str(v)
        values["@c"+str(i)]=t["header"][c]
    text=" ".join(values.get(w,w)for w in words)
    text=re.sub(r"\s+([.,:?!;'])",r"\1",text)
    return text[:1].upper()+text[1:]


def utterances(t,p,speaker,n=4):
    candidates=[]
    seen=set()
    for order in itertools.permutations(p["conds"]):
        q=dict(p,conds=list(order))
        for words,count in speaker.get(form(q),[])[:n*2]:
            if len(candidates)>=n:break
            s=render(t,q,words)
            if s not in seen:
                candidates.append(s)
                seen.add(s)
        if len(candidates)>=n:break
    return candidates


def value_index(t):
    index=defaultdict(set)
    for row in t["rows"]:
        for j,v in enumerate(row):
            toks=tuple(token(v))
            if 0<len(toks)<=20:index[toks].add(j)
    starts=defaultdict(list)
    for k in index:starts[k[0]].append((k,index[k]))
    return starts


def ground(t,question,index):
    """The reader has the schema and table, no target fields or answer."""
    words=token(question)
    hits={}
    for i,w in enumerate(words):
        for k,columns in index.get(w,()):
            if tuple(words[i:i+len(k)])==k:hits[i,i+len(k)]=sorted(columns)
        if number(w)is not None and (i,i+1)not in hits:
            hits[i,i+1]=[j for j,k in enumerate(t["types"])if k=="real"]
    keys=sorted(hits,key=lambda p:(p[0]-p[1],p))
    used=set()
    bound=[]
    for a,b in keys:
        if used.intersection(range(a,b)):continue
        if not hits[a,b]:continue
        if len(words[a])==1 and not words[a].isalnum():continue
        bound.append((a,b,hits[a,b]))
        used.update(range(a,b))
    return words,sorted(bound)[:10]


def base_features(t,words,span,index):
    col=token(t["header"][index])
    found=spans(words,col)
    n=max(1,len(words))
    cs=set(col)
    exact=set(words)&cs
    partial=[i for i,w in enumerate(words)if w in cs]
    # Surface similarity and relative positions, without prewritten synonyms.
    def stem(w):return w[:max(3,len(w)-1)]
    stemmed={stem(x)for x in col}&{stem(x)for x in words}
    f=[bool(found),len(exact),len(exact)/max(len(cs),1),len(stemmed),len(col),len(partial),
       len(found),min(partial,default=n)/n,max(partial,default=-1)/n,
       index/max(1,len(t["header"])),int(t["types"][index]=="real"),n,len(span),
       sum(index in ids for a,b,ids in span),sum(index in ids and len(ids)==1 for a,b,ids in span),
       sum(len(ids)==1 for a,b,ids in span)]
    for j in range(3):
        at=span[j][0]if j<len(span)else n+1
        f.extend([min((abs(a-at)for a in partial),default=100),sum(a<at for a in partial),sum(a>=at for a in partial)])
    return f


def featurize(t,question,index):
    words,bindings=ground(t,question,index)
    cols=[base_features(t,words,bindings,j)for j in range(len(t["header"]))]
    rows=[]
    for i,(a,b,ids)in enumerate(bindings):
        for j in ids:
            positions=[u for u,v in spans(words,token(t["header"][j]))]
            extra=[i,len(ids),b-a,a/max(1,len(words)),b==len(words),number(words[a])is not None,
                   min((abs(pos-a)for pos in positions),default=100),
                   min((a-pos for pos in positions if pos<a),default=100)]
            context=" ".join(words[max(0,a-5):a]+["VAL"]+words[b:b+2])
            rows.append((j," ".join(words[a:b]),a,cols[j]+extra,context))
    return cols,rows," ".join(words)


def fit_reader(tables,rows):
    import numpy as np
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    columns=[];correct=[];links=[];positive=[]
    contexts=[];operators=[];sentences=[];aggs=[]
    @lru_cache(maxsize=256)
    def ix(tid):return value_index(tables[tid])
    for tid,question,p in rows:
        f,edges,s=featurize(tables[tid],question,ix(tid))
        columns.extend(f)
        correct.extend(int(j==p["sel"])for j in range(len(f)))
        sentences.append(s);aggs.append(p["agg"])
        targets={(c,normalize(v)):k for c,k,v in p["conds"]}
        for j,v,a,g,h in edges:
            k=targets.get((j,normalize(v)))
            links.append(g);positive.append(int(k is not None))
            if k is not None:contexts.append(h);operators.append(k)
    def tree(x,y):
        return HistGradientBoostingClassifier(max_iter=70,max_leaf_nodes=19,min_samples_leaf=18,random_state=270,
           early_stopping=False).fit(np.array(x,dtype="float32"),y)
    def classifier(x,y):
        dictionary=TfidfVectorizer(ngram_range=(1,2),min_df=2,max_features=27000,sublinear_tf=True)
        a=dictionary.fit_transform(x)
        if len(set(y))==1:return (None,y[0])
        return dictionary,LogisticRegression(solver="lbfgs",C=9,max_iter=150,random_state=274).fit(a,y)
    return tree(columns,correct),tree(links,positive),classifier(sentences,aggs),classifier(contexts,operators)


def listen(reader,tables,requests):
    import numpy as np
    def cls(model,items):
        if model[0]is None:return [model[1]]*len(items)
        return model[1].predict(model[0].transform(items)).tolist()
    selection,bindings,aggs,operators=reader
    @lru_cache(maxsize=200)
    def ix(tid):return value_index(tables[tid])
    result=[]
    for base in range(0,len(requests),512):
        q=requests[base:base+512]
        features=[featurize(tables[t],s,ix(t))for t,s in q]
        cols=[x for c,_,_ in features for x in c]
        edges=[e for _,es,_ in features for e in es]
        sel=selection.predict_proba(np.array(cols,dtype="float32"))[:,1]
        scores=bindings.predict_proba(np.array([e[3]for e in edges],dtype="float32"))[:,1]if edges else []
        k=cls(operators,[e[4]for e in edges])if edges else []
        op=cls(aggs,[s for _,_,s in features])
        i=j=0
        for o,(c,links,_)in zip(op,features):
            chosen=int(np.argmax(sel[i:i+len(c)]))
            seen=set()
            claims=[]
            for pos in sorted(range(len(links)),key=lambda a:-scores[j+a]):
                column,v,a,_,_=links[pos]
                if a in seen or scores[j+pos]<.50:continue
                claims.append([column,k[j+pos],v]);seen.add(a)
            result.append(dict(sel=chosen,agg=o,conds=claims))
            i+=len(c);j+=len(links)
    return result
