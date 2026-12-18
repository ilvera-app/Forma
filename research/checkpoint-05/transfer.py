from compose import *
later={(r['id'],r['site']):r for r in map(json.loads,(D/'repeat.jsonl').read_text().splitlines())}
counts=Counter()
for r in read():
    tr,_=split(r)
    if not(witness(tr,0) and witness(tr,1)):continue
    q=later.get((r['id'],r['site']))
    if q is None:continue
    assert q['key']==r['key']
    base=fit(tr);one,extended,full=search(tr,base)
    xp={x for x,v,y in tr};vp={v for x,v,y in tr}
    c=Counter()
    for call in q['calls']:
        x=call['ctx'][0]
        if x in xp:continue
        for v,y in zip(q['pool'],call['ys']):
            if v in vp:continue
            c['n']+=1
            if y is None:c['missing']+=1;continue
            for name,rule in zip(['single','gate','joint','one','extended','full'],[*base,one,extended,full]):
                c[name]+=apply(rule,x,v)==y
    if not c['n']:continue
    c['sites']=1;counts.update(c)
    if c['full']!=c['extended'] or c['joint']!=c['single']:
        print(r['name'],r['id'],r['site'],full,dict(c))
print(counts)

