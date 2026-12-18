from base import *
from oracle import good
counts=collections.Counter()
for row in old():
    for e in walk(row[-1]):
        if good(e):
            for a in e[1:]:
                if isinstance(a,int):counts[a]+=1
weights={('new' if s['size']>1 else s['body'][0]):s['owners'] for s in load('library.json')}
save('prior.json',dict(ops=weights,literals=dict(counts.most_common(24))))
