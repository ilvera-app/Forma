import json, glob, collections
rows=[json.load(open(f)) for f in glob.glob('data/out/model_*.json')]
c=collections.Counter(); w=collections.Counter(); tot=collections.Counter()
for r in rows:
    a=r['A']['status']; c[a]+=1
    if a!='ok': w[r['A']['why'].split(':')[0][:50]]+=1
    else:
        m=r['model']
        for k in ('n','match','mismatch','undet','cut'): tot[k]+=m[k]
        if m['mismatch']: print('MISMATCH', r['i'], r['lib'], r['name'], m['bad'][:2])
print(len(rows), c); print(w.most_common(30)); print(tot)
