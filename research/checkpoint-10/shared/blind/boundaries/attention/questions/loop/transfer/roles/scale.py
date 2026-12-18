from roles import *
from itertools import permutations
def labels(fun,x,A,fn):
    z=x[:,A].transpose(1,0,2).reshape(-1,A.shape[1])
    return fn(fun,z).reshape(len(A),len(x))
def match(fun,x,y,A,fn):
    tally=(labels(fun,x,A,fn)!=y).sum(1)
    return np.minimum(tally,len(x)-tally),tally>len(x)//2
def local(start,n):
    # May include duplicates. Charge both searches fully.
    return np.vstack([start,neighbors(start[0],n),neighbors(start[1],n)])
def run():
    model=dict(np.load(B/'metric.npz'))
    t=time.perf_counter();source=source_bank(6)
    print('cold six-slot descriptors',time.perf_counter()-t,'bytes',source.nbytes,flush=True)
    lib=library(6)
    data=[]
    for n in (6,8,10):
        for seed in [142,219]:
            r=np.random.default_rng(seed+n)
            A=np.array(list(permutations(range(n),6)),np.int16)
            print(n,seed,'exhaustive index bytes',A.nbytes,flush=True)
            for i,fun in enumerate(lib):
                p=r.permutation(n)[:6];flip=int(r.integers(2))
                x=draws(r,32,n);q=draws(r,512,n)
                y=oracle(fun,x[:,p])^flip
                target=oracle(fun,q[:,p])^flip
                fn=Kernel()
                for name in ('learned','simple','local-random','random','exhaustive'):
                    start=time.perf_counter()
                    if name=='exhaustive':arr=A
                    elif name=='random':arr=r.random((size,n)).argsort(1)[:,:6]
                    elif name=='local-random':arr=local(r.random((2,n)).argsort(1)[:,:6],n)
                    else:
                        raw=moments(x,y[None,:])[0]
                        order=align(source[i:i+1],raw,model if name=='learned' else None)[:,0]
                        arr=local(order,n)
                        size=len(arr)
                    results=[match(fun,x,y,arr[j:j+4096],fn) for j in range(0,len(arr),4096)]
                    loss,inv=[np.concatenate(v) for v in zip(*results)]
                    best=int(loss.argmin())
                    elapsed=time.perf_counter()-start
                    if name=='exhaustive':assert loss[best]==0
                    pred=oracle(fun,q[:,arr[best]])^int(inv[best])
                    data.append([n,seed,i,name,len(arr),elapsed,float((pred!=target).mean()),int(loss[best]),int((loss==loss.min()).sum())])
            print('finished',n,seed,flush=True)
            (B/'scale.json').write_text(json.dumps(data))
    summarize(data)
def summarize(data):
    for n in (6,8,10):
        for m in ['learned','simple','local-random','random','exhaustive']:
            a=np.array([r[4:] for r in data if r[0]==n and r[3]==m])
            print(n,m,'budget ms loss perfect tied',int(a[0,0]),round(1000*a[:,1].mean(),3),round(a[:,2].mean(),5),sum(a[:,2]==0),sum(a[:,4]>1))
        def loss(m):return np.array([r[6] for r in data if r[0]==n and r[3]==m]).reshape(2,-1).mean(0)
        for m in ('simple','random','exhaustive'):
            d=loss('learned')-loss(m)
            print('learned minus',m,np.quantile(np.random.default_rng(411).choice(d,(5000,len(d))).mean(1),[.025,.975]))
if __name__=='__main__':
    with threadpool_limits(limits=1):run()
