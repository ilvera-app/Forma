"""Independent global enumeration for an early field-product read. Check values and derivatives."""
from rehearsal import *
import itertools
def reference(s,b):
    v=s[1][0]
    n=s[0].shape[1]
    near=b['cases'][0]
    count=b['multiplicity'][0]
    result=[]
    extra=[None]*len(v)
    for skip in range(n):
        bank=[[-1]+[i*3+j for i,k in enumerate(b['ptr'][0,:,0]) if k==c
                     for j in range(3) if v[i,j]>INF/2] for c in range(n)if c!=skip]
        possibilities=list(itertools.product(*bank))
        cost=[]
        values=[]
        for seq in possibilities:
            accepted=torch.ones(len(count),dtype=torch.bool)
            score=v.sum()*0
            for k in seq:
                if k<0:continue
                j,op=divmod(k,3)
                accepted=accepted&(near[:,j]==op)
                score=score+v[j,op]
            cost.append(score)
            values.append(accepted.double())
        expected=torch.stack(cost).softmax(0)@torch.stack(values)
        result.append(count@expected)
        for j,k in enumerate(b['ptr'][0,:,0]):
            if k!=skip:continue
            extra[j]=torch.stack([count@(expected*(near[:,j]==op))for op in range(3)])
    return torch.cat([torch.stack(result),torch.stack(extra).flatten()])

def check():
    torch.manual_seed(138281)
    rng=np.random.default_rng(1287)
    count=0;worst=0.;peak=0.
    for n in range(1,6):
        for trial in range(26):
            values=rng.integers(1,7)
            rows=rng.integers(1,10)
            fields=torch.from_numpy(rng.integers(0,n,(1,values,3)))
            numeric=torch.from_numpy(rng.integers(2,size=(1,n,1))).bool()
            m=torch.ones((1,n),dtype=torch.bool)
            b=dict(ptr=fields,c=numeric,cmask=m,vmask=torch.ones((1,values),dtype=torch.bool),
                 cases=torch.from_numpy(rng.integers(4,size=(1,rows,values))),
                 multiplicity=torch.from_numpy(rng.integers(1,6,size=(1,rows))).double())
            free=torch.randn((1,values,3),dtype=torch.double,requires_grad=True)
            s=legal((torch.ones((1,n,6),dtype=torch.double),free*(120. if trial<4 else 3.),None),b)
            _,g,_=reduce_choices(s,b)
            a,x=effects(s[1],b,m,g)
            estimate=torch.cat([a[...,0].flatten(),x[...,0].flatten()])
            truth=reference(s,b)
            scale=torch.randn_like(estimate)
            err=(estimate-truth).abs().max()
            u=torch.autograd.grad(estimate@scale,free,retain_graph=True)[0]
            w=torch.autograd.grad(truth@scale,free)[0]
            deviation=float((u-w).abs().max())
            assert err<1.e-9 and deviation<1.e-8 and torch.isfinite(u).all()
            count+=1
            worst=max(worst,float(err.detach()))
            peak=max(peak,deviation)
    print(count,worst,peak,flush=True)
    put(D/'rehearsal-check.json',dict(cases=count,values=worst,derivatives=peak,method=sha(D/'rehearsal.py')))
if __name__=='__main__':check()
