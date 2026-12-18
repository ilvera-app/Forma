"""Audit sensitivity to which two values are used and which six calls are kept."""
from score import *
from itertools import combinations
s=collections.Counter();examples=[]
for line in (D/'budget.jsonl').read_text().splitlines():
    r=json.loads(line);tr=r['calls'][:24];te=r['calls'][24:]
    js=[0,1,4,5,6,7,8,9]
    def measure(cs,ids):
        cols=[j for j in range(len(cs[0]['ctx'])) if len({c['ctx'][j] for c in cs})>1]
        f=fit([(r['pool'][j],c['ctx'],c['ys'][j]) for c in cs for j in ids],[-1]+cols)
        return sum(f(r['pool'][j],c['ctx'])==c['ys'][j] for c in te for j in [2,3])
    small=[measure(tr,p) for p in combinations(js,2)]
    wide=[measure(tr[k::4],js) for k in range(4)]
    s['two mean']+=sum(small)/28;s['eight mean']+=sum(wide)/4
    s['eight better' if sum(wide)*7>sum(small) else 'two better' if sum(wide)*7<sum(small) else 'tie']+=1
    if wide[0]>small[0] and len(examples)<4:examples.append((r['pkg'],r['name'],r['pool'][:4],te[0]['ys'],small[0],wide[0]))
print(s)
print(ascii(examples))

