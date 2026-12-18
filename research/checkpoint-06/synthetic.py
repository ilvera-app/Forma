from loop import *
import json,time
from pathlib import Path
D=Path(__file__).resolve().parent
def run(seed,kind):
    rng=np.random.default_rng(seed)
    def basis():return np.linalg.qr(rng.normal(size=(55,3)))[0]
    shared=basis();new=basis()
    def task(i,n,stage):
        x=rng.normal(size=(n+100,10))
        z=products(x)
        w=basis() if kind=='private' else new if kind=='shift' and stage=='test' else shared
        y=x@rng.normal(size=10)*.2
        y+=x[:,0]*x[:,1]*x[:,2] if kind=='cubic' else z@w@rng.normal(size=3)
        return Task(str(i),x[:n],y[:n],x[n:],y[n:])
    tr=[task(i,100,'fit') for i in range(40)]
    judge=[task(i,18,'judge') for i in range(40)]
    models,h=variants(tr,judge,seed+100)
    te=[task(i,18,'test') for i in range(40)]
    result={}
    for name,w in models.items():
        err=np.array([predict(t,w)-t.truth for t in te])
        result[name]=[float(np.mean(err**2)),int(np.sum(np.max(abs(err),axis=1)<1e-6))]
    return dict(seed=seed,kind=kind,history=h,k=models['learned'].shape[1],results=result)
if __name__=='__main__':
    tick=time.perf_counter();out=[]
    for kind in ['shared','private','cubic','shift']:
        runs=[run(i,kind) for i in range(5)];out.extend(runs)
        print(kind,'kept',[r['k'] for r in runs])
        for method in runs[0]['results']:
            x=np.array([r['results'][method] for r in runs])
            print(method,round(x[:,0].mean(),6),int(x[:,1].sum()))
    (D/'synthetic.json').write_text(json.dumps(out,default=bool))
    print('seconds',round(time.perf_counter()-tick,2))

