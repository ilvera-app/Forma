"""Small expression learner. Independent of source and function name."""
import os
for var in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[var]='1'
import numpy as np
from archive import D,json,time,collections
def equal(p,q):
    return np.isfinite(p)&np.isfinite(q)&(p==q)&(np.signbit(p)==np.signbit(q))
def expressions(x, interest=None):
    # Enumerate up to 6 nodes, keeping the shortest representative per training signature.
    layers=[[],[]]; seen=set()
    def keep(name,v):
        sig=v[:16].tobytes()
        if interest is not None and sig in interest and np.isfinite(v[:16]).all():
            interest[sig].append((name,v.copy()))
        if np.isfinite(v[:16]).all() and sig not in seen:
            seen.add(sig);layers[-1].append((name,v))
    keep('x',x)
    for k in (0,1,2,3,5,10):keep(str(k),np.full_like(x,k))
    unary={'neg':np.negative,'abs':np.abs,'floor':np.floor,'ceil':np.ceil,'trunc':np.trunc}
    binary={'+':np.add,'-':np.subtract,'*':np.multiply,'/':np.divide}
    with np.errstate(all='ignore'):
        for size in range(2,7):
            layers.append([])
            for n,v in layers[size-1]:
                for op,f in unary.items():keep(op+'('+n+')',f(v))
            for s in range(1,size-1):
                for a,u in layers[s]:
                    for b,v in layers[size-1-s]:
                        for op,f in binary.items():keep('('+a+op+b+')',f(u,v))
            print('size',size,'distinct new predictions',len(layers[-1]),flush=True)
    return [t for layer in layers for t in layer]
def main():
    data=json.loads((D/'numbers.json').read_text())
    x=np.array(data['x'],dtype=float);rows=data['rows']
    assert len(x)==58
    tick=time.monotonic()
    candidates=expressions(x)
    names=[s for s,v in candidates];pred=np.stack([v for s,v in candidates])
    print('expressions',len(candidates),'seconds',time.monotonic()-tick,'eligible',len(rows),'packages',len(set(r['pkg'] for r in rows)))
    stats=collections.defaultdict(collections.Counter)
    fits=[];examples={}
    for r in rows:
        y=np.array(r['y'],float)
        # Exact-fit count is the only objective. Break ties by enumeration order.
        idx=equal(pred[:,:16],y[:16]).sum(1).argmax()
        knn=y[np.argmin(abs(x[:,None]-x[:16]),axis=1)]
        for label,v in [('copy',x),('nearest',knn),('linear',np.interp(x,x[:16],y[:16])),('expression',pred[idx])]:
            valid=equal(v,y)
            train=bool(valid[:16].all()); accepted=train and bool(valid[16:24].all())
            general=bool(valid[24:40].all());edge=bool(valid[40:].all())
            stats[label].update(dict(train=int(train),accepted=int(accepted),ordinary_hits=int(valid[24:40].sum()),edge_hits=int(valid[40:].sum()),
                all_test=int(general and edge),accepted_survive=int(accepted and general and edge)))
            if label=='expression':
                if train:
                    fail=np.flatnonzero(~valid)
                    witness=[float(x[fail[0]]),str(v[fail[0]]),str(y[fail[0]])] if len(fail) else None
                    fits.append([r['pkg'],r['name'],r['id'],names[idx],accepted,witness])
                key='fails_after_check' if accepted and not (general and edge) else 'survives' if accepted else 'miss'
                if key not in examples:examples[key]=(r['pkg'],r['name'],names[idx],r['id'])
    for k,v in stats.items():print(k,dict(v))
    print('ordinary / edge denominators',len(rows)*16,len(rows)*18)
    print('examples',ascii(examples))
    print('formula counts',collections.Counter(z[3] for z in fits).most_common(12))
    (D/'fits.json').write_text(json.dumps(fits,indent=1))
if __name__=='__main__':main()
