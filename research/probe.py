"""Compare cross-package pairs using the stored PROJ2 trace columns. No execution of package code."""
from pathlib import Path
import gzip, json, itertools, collections, re
folder = Path(__file__).resolve().parents[1]/'fork_az/guided/proj2/out'
records = {}
for path in sorted(folder.glob('*/read.json.gz')):
    with gzip.open(path,'rt',encoding='utf8') as f:
        d=json.load(f)
    for r in d['rows']:
        if len(r.get('real') or []) != 2486:
            continue
        label=(d['pkg'],r['name'])
        vals=tuple(r['real'])
        key=(d['pkg'],r['id'])
        if key in records:
            assert records[key]==(label,vals)
        records[key]=(label,vals)
print('packages, functions',len({p for p,i in records}),len(records))

import math,statistics
groups=collections.defaultdict(list)
for label,vals in records.values():
    groups[vals[:480]].append((label,vals[480:]))
pairs=[]
for g,rows in enumerate(groups.values()):
    for ((p,n),a),((q,m),b) in itertools.combinations(rows,2):
        if p==q:continue
        diff=frozenset(i for i,(x,y) in enumerate(zip(a,b)) if x!=y)
        pairs.append((g,{p,q},diff))
N=2006
assert len(pairs)==805
print('pairs, distinguishable, groups',len(pairs),sum(bool(d) for _,_,d in pairs),len(set(g for g,_,_ in pairs)))
scores=collections.defaultdict(lambda: collections.defaultdict(list))
def add(name,k,g,x):
    scores[name,k][g].append(x)
support=[]
first=collections.Counter()
single=collections.Counter()
for g,packages,d in pairs:
    single.update(d)
    for k in (1,8,32):
        add('uniform',k,g,1-math.comb(N-len(d),k)/math.comb(N,k))
        add('order',k,g,int(any(i<k for i in d)))
    for strict in (False,True):
        counts=[0]*N
        used=0
        for h,other,diffs in pairs:
            if (strict and g==h) or not packages.isdisjoint(other):continue
            used+=1
            for i in diffs:counts[i]+=1
        if strict:support.append(used)
        ranked=sorted(range(N),key=counts.__getitem__,reverse=True)
        if strict:first[ranked[0]]+=1
        for k in (1,8,32):
            add('strict' if strict else 'packages',k,g,int(not d.isdisjoint(ranked[:k])))
print('strict training pairs min, median, max',min(support),statistics.median(support),max(support))
for (name,k),bygroup in sorted(scores.items()):
    x=sum(sum(v) for v in bygroup.values())
    print(name,k,round(x,3),'pair %',round(100*x/len(pairs),2),'group %',round(100*statistics.mean(statistics.mean(v) for v in bygroup.values()),2))
print("strict first choice frequency (index relative to new probes)",first.most_common(5))
print("post hoc single-input splits",single.most_common(5))
# Inspect literal strings in this dataset without executing the pickle.
import pickletools
with (folder.parents[1]/'pred1/data.pkl').open('rb') as f:
    fields=[]
    for op,arg,pos in pickletools.genops(f):
        if not fields:
            if op.name=='SHORT_BINUNICODE' and arg=='inputs' and pos==152100489:
                fields.append(arg)
        elif op.name=='APPENDS':break
        elif op.name=='SHORT_BINUNICODE':fields.append(arg)
        else:assert op.name in ('EMPTY_LIST','MEMOIZE','FRAME','MARK')
assert len(fields)==481, "Original dataset changed, inspect input list"
inputs=fields[1:]
for file in ('fresh_inputs.json','adv.json'):
    inputs+=json.loads((folder/file).read_text(encoding="utf-8"))
inputs=list(dict.fromkeys(inputs))
assert len(inputs)==2486
print("input at column 482",repr(inputs[482]))
