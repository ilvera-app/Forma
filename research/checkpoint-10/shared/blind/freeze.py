from collect import D,np,hashlib
import heapq,collections,json
def hist(rows,alphabet):
    m=np.zeros((len(rows),len(alphabet)))
    np.add.at(m,(np.arange(len(rows))[:,None],np.searchsorted(alphabet,rows)),1/64)
    return m

def fit(rows):
    symbols,counts=np.unique(rows,return_counts=True)
    H=hist(rows,symbols)
    # Binary prefix code includes an escape symbol for unseen patterns.
    heap=[(int(c),[int(s)]) for s,c in zip(symbols,counts)]+[(1,[-1])]
    heapq.heapify(heap)
    bits={s:'' for _,ss in heap for s in ss}
    while len(heap)>1:
        a,x=heapq.heappop(heap); b,y=heapq.heappop(heap)
        for s in x:bits[s]='0'+bits[s]
        for s in y:bits[s]='1'+bits[s]
        heapq.heappush(heap,(a+b,x+y))
    return dict(symbols=symbols,prior=counts/counts.sum(),words=np.array([bits[int(s)] for s in symbols]+[bits[-1]]))
if __name__=='__main__':
    rows=np.load(D/'dev.npz')['rows']
    rows=np.random.default_rng(433).permutation(rows)
    model=fit(rows)
    for n in (64,512,len(rows)):
        X=hist(rows[:n],model['symbols'])
        mean=X.mean(0)
        _,_,V=np.linalg.svd(X-mean,full_matrices=False)
        model['mean'+str(n)]=mean
        model['axes'+str(n)]=V[:16]
    np.savez(D/'frozen.npz',**model)
    print('rows, joint patterns',len(rows),len(model['symbols']))
    for f in ('plan.md','collect.py','dev.npz','freeze.py','memory.py','frozen.npz'):
        print(f,hashlib.sha256((D/f).read_bytes()).hexdigest())
