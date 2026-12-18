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
for k in (16,64,480):
    groups=collections.defaultdict(list)
    for label,v in records.values():
        groups[v[:k]].append((label,v))
    counts=collections.Counter()
    examples={}
    for group in groups.values():
        for ((p,n),a),((q,m),b) in itertools.combinations(group,2):
            if p==q:continue
            same=bool(n and m and n==m)
            diff=a!=b
            counts[same,diff]+=1
            if (same,diff) not in examples:
                examples[same,diff]=(p,n,q,m,next((i for i in range(k,len(a)) if a[i]!=b[i]),None))
    print('prefix',k,'(same name, later difference)',sorted(counts.items()))
    if k==480:print(examples)
for label,vals in records.values():
    if label in [('@allurereport/core-api','capitalize'),('@billdaddy/strkit','capitalize')]:
        print(label,"column 482",repr(vals[482]))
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
