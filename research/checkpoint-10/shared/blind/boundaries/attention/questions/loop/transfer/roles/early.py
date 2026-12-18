from refine import *
from itertools import permutations
def run():
    old=json.loads((B/'scale.json').read_text())
    goal={(n,seed,i):loss for n,seed,i,name,size,t,loss,*_ in old if name=='exhaustive'}
    lib=library(6);out=[]
    for n in (6,8,10):
        A=np.array(list(permutations(range(n),6)),np.int16)
        for seed in [142,219]:
            r=np.random.default_rng(seed+n)
            for i,fun in enumerate(lib):
                p=r.permutation(n)[:6];flip=int(r.integers(2))
                x=draws(r,32,n);q=draws(r,512,n)
                y=oracle(fun,x[:,p])^flip
                target=oracle(fun,q[:,p])^flip
                r.random((2,n));r.random((2+2*len(steps(n)),n))
                fn=Kernel();start=time.perf_counter()
                for j in range(0,len(A),128):
                    loss,inv=match(fun,x,y,A[j:j+128],fn)
                    if loss.min()==0:
                        k=int(loss.argmin());break
                elapsed=time.perf_counter()-start
                err=np.mean((oracle(fun,q[:,A[j+k]])^int(inv[k]))!=target)
                assert err==goal[n,seed,i]
                out.append([n,seed,i,min(j+128,len(A)),j+k+1,elapsed,err])
        a=np.array([row[3:] for row in out if row[0]==n])
        print(n,'checked, first match, mean ms, median ms, error',a[:,0].mean(),a[:,1].mean(),1000*a[:,2].mean(),1000*np.median(a[:,2]),a[:,3].mean(),flush=True)
    (B/'early.json').write_text(json.dumps(out))
if __name__=='__main__':run()
