"""Observed variation on crossed inputs, with the reserved replacements never fitted."""
from score import *
def changes(calls,js):
    def varies(vals):return len({v for v in vals if v is not None})>1
    v=any(varies(c['ys'][j] for j in js) for c in calls)
    x=any(varies(c['ys'][j] for c in calls) for j in js)
    return [v,x,v and x]
def compare(rows,budget):
    cm=collections.defaultdict(collections.Counter)
    res=collections.defaultdict(collections.Counter)
    diff=collections.Counter()
    for r in rows:
        if len(r['pool'])<4:continue
        tr=[c for c in r['calls'] if c['i']<24]
        te=[c for c in r['calls'] if c['i']>=24]
        if not te:continue
        truth=changes(te,[2,3])
        designs=[('two',tr,[0,1])]
        if budget:
            assert len(tr)==24 and len(r['pool'])==10
            designs.append(('eight',tr[::4],[0,1,4,5,6,7,8,9]))
        totals=[]
        for name,cs,js in designs:
            obs=changes(cs,js)
            for k,p,q in zip(['replacement','context','both'],obs,truth):
                cm[name,k]['TP' if p and q else 'FP' if p else 'FN' if q else 'TN']+=1
            data=[(r['pool'][j],c['ctx'],c['ys'][j]) for c in cs for j in js]
            cols=[j for j in range(len(cs[0]['ctx'])) if len({c['ctx'][j] for c in cs})>1]
            f=fit(data,[-1]+cols)
            stat=res[name];stat['sites']+=1;stat['missing train']+=sum(y is None for v,x,y in data)
            hits=0
            for c in te:
                for j in [2,3]:
                    p=f(r['pool'][j],c['ctx']);y=c['ys'][j]
                    hit=int(y is not None and y==p)
                    stat['test']+=1;hits+=hit;stat['missing test']+=y is None
                    if truth[2]:stat['both hits']+=hit;stat['both total']+=1
            stat['hits']+=hits;totals.append(hits)
        if budget:diff['eight wins' if totals[1]>totals[0] else 'two wins' if totals[0]>totals[1] else 'tie']+=1
    for k,c in cm.items():print(k,c)
    print(dict(res),diff)
print('original')
compare(read(D),False)
print('budget')
compare([json.loads(l) for l in (D/'budget.jsonl').read_text().splitlines()],True)

