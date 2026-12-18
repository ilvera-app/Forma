"""Oracle diagnostic only. Never train on these numbers."""
from software import *
from collections import Counter
jobs=prepare();groupscores=defaultdict(list);totals=Counter();examples=[]
for t,_ in jobs:
    cells=defaultdict(Counter)
    for x,y in zip(t.test,t.truth):cells[tuple(x)][int(y)]+=1
    conflict=[c for c in cells.values() if len(c)>1]
    misses=sum(min(c.values()) for c in conflict)
    loss=sum(c[0]*c[1]/sum(c.values()) for c in conflict)/len(t.truth)
    groupscores[t.group].append(loss)
    totals.update(sites=int(bool(conflict)),misses=misses,examples=len(t.truth),ambiguous=sum(sum(c.values()) for c in conflict))
    if conflict:examples.append((misses,t.label,max((c[0]+c[1],c[0],c[1]) for c in conflict)))
print(totals,'family error floor',np.mean([np.mean(v) for v in groupscores.values()]))
print(sorted(examples,reverse=True)[:5])

