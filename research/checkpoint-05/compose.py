"""Second grid, same split. Learn two edge cuts and join order."""
from evaluate import *
from collections import Counter
def cut(s,k):
    return s[k:] if k>=0 else s[:k]
def slices(s):
    return [(k,cut(s,k)) for k in (0,1,-1,2,-2,3,-3,4,-4,5,-5)]
def search(tr,base):
    un=Counter();bi=Counter()
    for x,v,y in tr:
        if not y or y[0]!='s':continue
        a,b=x[1:],v[1:];target=y[1:]
        fields=[slices(a),slices(b)]
        for j in (0,1):
            for k,t in fields[j]:
                if t==target:un[j,k]+=1
                if not target.startswith(t):continue
                suffix=target[len(t):]
                for h,u in fields[1-j]:
                    if u==suffix:bi[j,k,h]+=1
    def update(old,c):
        if not c:return old
        best,n=c.most_common(1)[0]
        if n>1+sum(y is not None and apply(old,x,v)==y for x,v,y in tr):return ('slice',best)
        return old
    one=update(base[0],un)
    extended=update(base[2],un)
    return one,extended,update(extended,bi)
def apply(rule,x,v):
    if rule[0]!='slice':return predict(rule,x,v)
    j,k,*h=rule[1];fields=[x[1:],v[1:]]
    return 's'+cut(fields[j],k)+(cut(fields[1-j],h[0]) if h else '')
def score(file):
    rows=[json.loads(l) for l in (D/file).read_text().splitlines()]
    stats=collections.defaultdict(Counter);fam=collections.defaultdict(Counter)
    examples=[];start=time.perf_counter()
    for r,g in zip(rows,groups(rows)):
        tr,parts=split(r)
        if not(witness(tr,0) and witness(tr,1)):continue
        base=fit(tr);one,extended,full=search(tr,base)
        xp={x for x,v,y in tr if y!=None};vp={v for x,v,y in tr if y!=None}
        known={y for x,v,y in tr if y!=None}
        mem=memory([(v,[x],y) for x,v,y in tr],[-1,0])
        for tag,items in parts.items():
            c=Counter();sample=None
            for call,js in items:
                x=call['ctx'][0]
                for j in js:
                    v=r['pool'][j];y=call['ys'][j]
                    if tag=='pair' and (x not in xp or v not in vp):continue
                    c['n']+=1
                    pred={name:apply(rule,x,v) for name,rule in zip(['single','gate','joint','one','extended','full'],[*base,one,extended,full])}
                    pred['memory']=mem(v,[x])
                    if y is None:c['missing']+=1;continue
                    for name,p in pred.items():c[name]+=p==y
                    if y not in known:
                        c['novel']+=1;c['novelfull']+=y==pred['full'];c['noveljoint']+=y==pred['joint']
                    if y==pred['full'] and y!=pred['extended'] and sample is None:sample=(x,v,y)
            if not c['n']:continue
            c['sites']+=1;stats[tag].update(c)
            for a,b in [('joint','single'),('full','extended'),('full','one')]:
                fam[tag,a,b][g]+=c[a]-c[b]
            if tag=='new' and (c['full']!=c['extended'] or c['joint']!=c['single']):
                examples.append((r['pkg'],r['name'],r['id'],c['joint']-c['single'],c['full']-c['extended'],full,sample))
    print(file,round(time.perf_counter()-start,2))
    for k,c in stats.items():print(k,dict(c))
    for k,c in fam.items():print(k,len(c),sum(v>0 for v in c.values()),sum(v<0 for v in c.values()))
    for t in examples:print(ascii(t)[:350])
if __name__=='__main__':
    score('grid.jsonl');score('repeat.jsonl')

