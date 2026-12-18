from score import *
rows=read(D)
ct=collections.Counter();sites=collections.Counter();examples={}
for r in rows:
    tr=[c for c in r['calls'] if c['i']<24];te=[c for c in r['calls'] if c['i']>=24]
    if not te:continue
    data=records(r,tr)
    cols=[j for j in range(len(tr[0]['ctx'])) if len({c['ctx'][j] for c in tr})>1] or [0]
    s=choose(data,cols);rev=choose(data,cols[::-1])
    ct['order sensitive']+=s!=rev
    ct['input reversed']+=rev==0
    ct['earlier helper available']+=len(cols)>2
    ct['only one new replacement']+=len(r['pool'])==3
    if len(r['pool'])!=4:continue
    ct['fresh sites']+=1
    test=[(v,c['ctx'],y) for c in te for v,y in zip(r['pool'][2:],c['ys'][2:])]
    hit={}
    for j in cols+[-1]:
        fn=fit(data,[-1,j] if j!=-1 else [-1])
        hit[j]=sum(fn(v,x)==y for v,x,y in test)
    ct['oracle']+=max(hit.values())
    ct['random expectation']+=sum(hit[j] for j in cols)/len(cols)
    ct['reverse']+=hit[rev];ct['selected']+=hit[s]
    ct['total']+=len(test)
    ct['better than input sites']+=hit[s]>hit[0]
    ct['worse than input sites']+=hit[s]<hit[0]
    ct['better than input possible']+=max(hit.values())>hit[0]
    ct['copy replacement']+=sum(v==y for v,x,y in test)
    ct['copy input']+=sum(x[0]==y for v,x,y in test)
    ct['helper and input']+=sum(x[0]==y==v for v,x,y in test)
    ct['fixed v varies across calls']+=any(len({c['ys'][j] for c in te})>1 for j in (2,3))
    ct['v and context both vary']+=any(len({c['ys'][j] for c in te})>1 for j in (2,3)) and any(c['ys'][2]!=c['ys'][3] for c in te)
    for c in te:
        a,b=r['pool'][2:]
        if c['ctx'][1] in (a,b) or (c['ys'][2]==c['y'])==(c['ys'][3]==c['y']):continue
        key=(r['pkg'],r['name'],r['id'],r['site'])
        sites[key]+=1
        examples.setdefault(key,(r['pool'],c['ctx'],c['y'],c['ys']))
print(ct)
print('difficult sites',len(sites),'packages',len({k[0] for k in sites}))
for k,n in sites.most_common(6):print(ascii((k,n,examples[k]))[:360])

