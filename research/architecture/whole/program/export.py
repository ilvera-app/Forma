"""Export once. Audit roundoff and differences against the original implementation."""
from learn import *
import portable
from development import opened
from exact import top
from collections import Counter

def export():
    key=portable.NAME
    trained=load(D/(key+'.json'))
    w=sha(C/key/'best.pt')
    assert w==trained['selected_hash']
    net,epoch=opened(key)
    out=RAW/'portable.npz'
    if not out.exists():np.savez(out,**{k:v.numpy()for k,v in net.state_dict().items()})
    with np.load(out,allow_pickle=False)as f:
        assert set(f.files)==set(net.state_dict())
        for k,v in net.state_dict().items():assert np.array_equal(f[k],v.numpy())
    put(D/'portable.json',dict(name=key,source=w,epoch=epoch,weights=sha(out),size=out.stat().st_size,
              vocabulary=sha(RAW/'vocab.json'),ground=sha(D/'ground.py'),implementation=sha(D/'portable.py')))
    return net

@torch.inference_mode()
def compare():
    net=export()
    compact=portable.Compact()
    d=Data('dev')
    tally=Counter()
    err=[]
    margins=[]
    total=0
    before=time.perf_counter()
    for ids in d.batches():
        f=d.batch(ids)
        b=tensors(f)
        s=net(b)
        z=partition(s,b)
        yp,_=decode(s,b)
        for i,j in enumerate(ids):
            row={k:d.rows(k,j) for k in FIELDS}
            c,l,v=len(row['c']),len(row['q']),len(row['v'])
            row['edge']=row['edge'].reshape(c,l,12)
            out=compact.raw(row)
            target=s[0][i,:c].numpy(),s[1][i,:v].numpy(),s[2][i].numpy()
            for a,x in zip(out,target):
                assert np.array_equal(np.isfinite(a),x>-5.e5)
                live=np.isfinite(a)
                err.append(float(np.abs(a[live]-x[live]).max(initial=0.)))
            normal,ranked=portable.choices(out,row['ptr'][:,0])
            sigma=abs(normal-float(z[i]))
            tally['normalizer_error_gt_1e-4']+=int(sigma>1.e-4)
            assert sigma<.001
            expected=top(s,b['ptr'],c,v,i)
            assert len(ranked)==len(expected)
            swap=expected[0][1:]!=ranked[0][1:]
            b_diff=(yp[i,0]!=ranked[0][1]or sorted(x for x in yp[i,2:].tolist() if x>=0)!=sorted(ranked[0][2]))
            if swap or b_diff:
                margins.append(dict(item=int(j),difference=round(ranked[0][0]-ranked[1][0],8),
                                    reference_swap=bool(swap),batched_swap=bool(b_diff)))
                assert ranked[0][0]-ranked[1][0]<.001
            tally['changed_top_eight']+=int({x[1:]for x in expected}!={x[1:]for x in ranked})
            tally['changed_first']+=int(swap)
            tally['changed_batched_first']+=int(b_diff)
            err.append(sigma)
            total+=1
        if total%2048==0:print(total,max(err),dict(tally),flush=True)
    assert total==d.n and max(err)<.001
    print('done',total,dict(tally),len(margins),max(err),round(time.perf_counter()-before,1),flush=True)
    put(D/'portable-check.json',dict(cases=total,differences=tally,ties=margins,max_error=max(err),
            portable=sha(D/'portable.json'),test=sha(D/'export.py')))
if __name__=='__main__':compare()
