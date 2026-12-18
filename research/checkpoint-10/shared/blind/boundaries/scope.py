from zoom import *
from adapt import fresh
def audit(rows,groups):
    outside=reject=wrong=0;examples=[]
    for i,r in enumerate(rows):
        l=Counter(map(int,r[:32]));h=Counter(map(int,rows[i-1,32:]))
        outside+=int(any(not any(a.keys()<=g for g in groups) for a in (l,h)))
        c=l+h;symbols=sorted(c)
        n=np.array([c[t] for t in symbols]);truth=np.array([l[t] for t in symbols])
        L,H=boxes(symbols,n,groups)
        if not len(L):
            reject+=1;continue
        mask=np.array([[(t>>(2*e))&3!=3 for e in range(8)] for t in symbols],int)
        lo,hi=bounds(n,L,H,mask);total=n@mask
        actual=np.maximum(truth@mask,(n-truth)@mask)
        worst=np.maximum(hi.max(0),total-lo.min(0))
        best=np.maximum.reduce([np.maximum(lo,total-hi),np.broadcast_to((total+1)//2,lo.shape)]).min(0)
        if np.any((actual>worst)|(actual<best)):
            wrong+=1
            j=np.flatnonzero((actual>worst)|(actual<best))[0]
            examples.append([int(x) for x in (i,j,best[j],worst[j],actual[j])])
    print('outside, rejected, silently excluded true worst count, example',outside,reject,wrong,examples[:1])
if __name__=='__main__':
    known={tuple(k) for name in ('dev','eval') for _,k,*_ in json.loads((D/(name+'.json')).read_text())}
    for seed in [82211,912022]:
        rows=fresh(seed,1500,known)
        for tag in ('families','expanded'):
            print(seed,tag,flush=True)
            audit(rows,list(map(set,json.loads((D/(tag+'.json')).read_text()))))
