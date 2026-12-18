import json,glob,collections,os
rows=[]
for f in sorted(glob.glob((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/e2e/out/*/graph.json'))):
    g=json.load(open(f,encoding='utf8'))
    for k,n in g.items():
        if n['kind']!='fn': continue
        rows.append(n)
print(len(rows))
lv=collections.Counter(n['level'] for n in rows); print(lv)
c=collections.Counter()
for n in rows:
    if n['level']=='PROVEN': continue
    t=n['typed'] or {}
    st=t.get('status'); tr=(n['typed_replay'] or {}).get('state'); pv=(n['proof'] or {}).get('verdict')
    key=(st,tr,pv)
    c[key]+=1
for k,v in c.most_common(): print(v,k)
json.dump(rows,open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pr1/out/nodes.json'),'w'),default=str)
