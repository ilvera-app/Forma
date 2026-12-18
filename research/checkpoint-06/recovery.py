from loop import *
from collections import Counter
import time
def run(seed):
    rng=np.random.default_rng(seed)
    bank={k:np.linalg.qr(rng.normal(size=(55,3)))[0] for k in 'AB'}
    def sample(k,count,n=18):
        out=[]
        for i in range(count):
            x=rng.normal(size=(n+100,10))
            y=x@rng.normal(size=10)*.2+products(x)@bank[k]@rng.normal(size=3)
            out.append(Task(str(i),x[:n],y[:n],x[n:],y[n:]))
        return out
    def loss(w,ts):return mean(losses(ts,w))
    models={'initial':learn(sample('A',40,100),sample('A',40))[0],'linear':np.empty((55,0)),'full':np.eye(55)}
    current='initial';rows=[]
    for k in 'ABBA':
        before=current
        monitor=sample(k,12);scores={m:loss(w,monitor) for m,w in models.items()}
        best=min(scores,key=scores.get)
        if scores[current]>1.1*scores[best]+1e-8:current=best
        fallback=current
        grow=min(scores.values())>1e-8
        if grow:
            w=learn(sample(k,40,100),sample(k,40))[0]
            audit=sample(k,12)
            if loss(w,audit)<.99*min(loss(z,audit) for z in models.values()):
                current='new'+str(len(models));models[current]=w
        te=sample(k,40)
        rows.append((before,fallback,current,grow,*[loss(models[m],te) for m in (before,fallback,current,'initial')]))
    return rows
tick=time.perf_counter()
runs=[run(seed) for seed in range(600,605)]
for i,k in enumerate('ABBA'):
    rows=[r[i] for r in runs]
    print(i,k,Counter(r[:4] for r in rows),'before fallback final frozen',np.round(np.mean([r[4:] for r in rows],axis=0),7))
print('seconds',round(time.perf_counter()-tick,2))

