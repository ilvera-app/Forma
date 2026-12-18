"""After scoring only. No fitted predictors. Which targets have any perfect library member?"""
from bench import *
from policy import library
terms=list(rows('templates.jsonl'))
scores={(i,r,n):v for i,r,n,v in rows('results.jsonl')}
manifest=json.loads((D/'manifest.json').read_text())
for a,b in [(8,16),(16,32)]:
    print(a,b,'perfect transitions',collections.Counter((v['uncertain'][2],scores[i,r,b]['uncertain'][2]) for (i,r,n),v in scores.items() if n==a))
counts=collections.Counter()
for d in range(2,7):
    x=grids(d)[-1]
    pool={row.tobytes() for row in np.packbits(library(x).astype('u1'),axis=1)}
    for i,k,g,h in manifest:
        if k!=d:continue
        matched=np.packbits(oracle(terms[i][-1],x)).tobytes() in pool
        perfect=sum(scores[i,r,32]['uncertain'][2] for r in [0,1])
        counts[matched,perfect]+=1
print('single matches, number of perfect runs',counts)
print('regression example',terms[110],[(n,scores[110,0,n]['uncertain']) for n in (16,32)])
