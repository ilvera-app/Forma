from refine import *
from judge import check
def main():
    scale=json.loads((B/'scale.json').read_text())
    refined=json.loads((B/'refine.json').read_text())
    early=json.loads((B/'early.json').read_text())
    model=dict(np.load(B/'metric.npz'));S=source_bank(6)
    assert sum(1 for x in scale if x[3]=='exhaustive')==414
    lib=library(6)
    for n in (6,8,10):
        exhaustive=np.array([v[6] for v in scale if v[0]==n and v[3]=='exhaustive'])
        times=np.array([v[5] for v in early if v[0]==n])
        rows=np.array([v[4:] for v in refined if v[0]==n and v[3]=='refine'])
        print(n,'median, p95 checked',np.quantile(rows[:,0],[.5,.95]),'perfect fit',sum(rows[:,3]==0),'fit yet wrong',sum((rows[:,3]==0)&(rows[:,2]>0)),'mean speed ratio',times.mean()/rows[:,1].mean())
        assert len(rows)==len(exhaustive)==138
    r=np.random.default_rng(152);n=10
    for i,fun in enumerate(lib):
        p=r.permutation(n)[:6];flip=int(r.integers(2))
        x=draws(r,32,n);q=draws(r,512,n)
        y=oracle(fun,x[:,p])^flip
        target=oracle(fun,q[:,p])^flip
        r.random((2,n));r.random((2+2*len(steps(n)),n))
        init=align(S[i:i+1],moments(x,y[None,:])[0],model)[:,0]
        j,inv,count,miss=beam(fun,x,y,Kernel(),init,np.random.default_rng(9001+i+142))
        loss=np.mean((oracle(fun,q[:,j])^inv)!=target)
        a=next(a for a in refined if a[:4]==[10,142,i,'refine'])
        assert a[4]==count and a[6]==loss and a[7]==miss
        if not miss and i<8:
            targetRule=rename(fun,p.tolist());found=rename(fun,j.tolist())
            status,wit=check(n,targetRule if not flip else neg(targetRule),found if not inv else neg(found))
            print(i,'target',p,'found',j,'attempts',count,'errors',int(loss*512),'proof',status,wit)
if __name__=='__main__':main()
