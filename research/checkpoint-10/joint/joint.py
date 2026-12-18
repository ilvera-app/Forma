from pathlib import Path
import sys
D0=Path(__file__).resolve().parent
sys.path.insert(0,str(D0.parent/'shared/blind/boundaries/attention/questions/loop/transfer'))
from build import *
import math

def shortlist(bank,X,ids,bits,d):
    # All source templates mention each slot. Every permutation has one row.
    k=math.factorial(d)
    I=np.array(ids)
    H=(bank.packed[:,I//8]>>(7-I%8).astype('B'))&1
    err=(H!=bits).sum(1).reshape(-1,k)
    ratio=.06/.94
    mass=((ratio**err)+(ratio**(len(I)-err))).sum(1)
    group=np.argsort(-mass,kind='stable')[:16]
    idx=(group[:,None]*k+np.arange(k)).ravel()
    Q=np.unpackbits(bank.packed[idx],axis=1)[:,1152:1344].reshape(16,k,192)
    Q=np.concatenate([Q,1-Q],axis=1).astype(float)
    e=np.c_[err[group],len(I)-err[group]]
    return group,idx,Q,e

def run(mode,model,bank,X,e,ids,seed):
    group,idx,H,errors=model
    err=errors.copy()
    rng=np.random.default_rng(seed)
    used=np.zeros(192,bool)
    used[np.array(ids[8:])-1152]=True
    assert used.sum()==8
    log=[];leaders=[]
    for step in range(17):
        w=(.06/.94)**(err-err.min());w/=w.sum()
        mass=w.sum(1);top=int(mass.argmax())
        leaders.append([int(group[top]),int(w[top].argmax()%len(idx.reshape(16,-1)[0]))])
        if step==16:break
        if mode=='random':score=rng.random(192)
        elif mode=='staged' and step<8:
            # Weighted between-rule variance, marginalizing over role maps.
            means=np.einsum('ij,ijk->ik',w,H)/mass[:,None]
            score=(mass[:,None]*(means-(mass@means))**2).sum(0)
        else:
            p=w[top]@H[top]/mass[top] if mode=='staged' else w.ravel()@H.reshape(-1,192)
            score=p*(1-p)
        score[used]=-1
        j=int(score.argmax());used[j]=True
        bit=int(oracle(e,X[1152+j:1153+j])[0])
        err+=H[:,:,j]!=bit
        log.append([1152+j,bit])
    panel=np.unpackbits(bank.f[idx],axis=1).reshape(16,-1,256)
    pred=w.ravel()@np.concatenate([panel,1-panel],axis=1).reshape(-1,256)
    return pred,log,leaders

def evaluate():
    methods=['joint','staged','random']
    sets={}
    for tag in ('test','validation','cross'):
        data=read(P/'all.json') if tag=='cross' else read(HERE/(tag+'.json'))
        sets[tag]=(data,read(HERE/(tag+'-compact.json')),np.load(HERE/(tag+'-compact.npz'))['wide-nearest'])
    traces={t:{} for t in sets};results={t:[] for t in sets};times=Counter()
    for d in (3,4,5):
        w=Fast(d);Q=grids(d)[2]
        t=time.perf_counter();bank,_=build(w,Q)
        print('index',d,round(time.perf_counter()-t,3),flush=True)
        assert len(bank.items)==len(library(d))*math.factorial(d)
        for tag,(data,old,prior) in sets.items():
            for i,(repo,_,_,k,e) in enumerate(data):
                if k!=d:continue
                rec=old[str(i)]['empty'][0];ids=rec['I'][:16];bits=rec['y'][:16]
                np.testing.assert_array_equal(oracle(e,w.X[ids]),bits)
                start=time.perf_counter()
                model=shortlist(bank,w.X,ids,bits,d)
                times['shared']+=time.perf_counter()-start
                pred={'prior':prior[i]};logs={}
                for m in methods:
                    start=time.perf_counter()
                    pred[m],log,leaders=run(m,model,bank,w.X,e,ids,885+i)
                    times[m]+=time.perf_counter()-start
                    assert len(set(ids+[j for j,y in log]))==32
                    logs[m]=[log,leaders]
                traces[tag][i]=[ids,bits,logs]
                target=oracle(e,Q)
                results[tag].append([i,repo.split('/')[0].lower(),{m:[float(((v-target)**2).mean()),float(((v>.5)!=target).mean())] for m,v in pred.items()}])
    for tag,rec in results.items():
        labels=np.array([v[1] for v in rec]);owners=np.unique(labels)
        print(tag,len(rec),len(owners));stats={}
        for m in methods+['prior']:
            v=np.array([r[2][m] for r in rec])
            stats[m]=np.array([v[labels==o].mean(0) for o in owners])
            print(m,'owner Brier, wrong',stats[m].mean(0).round(6),'micro',v.mean(0).round(6))
        for m in ['staged','random','prior']:
            diff=stats['joint'][:,0]-stats[m][:,0]
            print('joint minus',m,round(diff.mean(),6),np.quantile(np.random.default_rng(815).choice(diff,(10000,len(diff))).mean(1),[.025,.975]),'owners improved',int(sum(diff<0)))
        paths=[x[2]['joint'][1] for x in traces[tag].values()]
        print('both leaders changed from start to finish',sum(a[0][0]!=a[-1][0] and a[0][1]!=a[-1][1] for a in paths))
        print('joint worst absolute',max(rec,key=lambda x:x[2]['joint'][0]))
    print('ms per case after shared prefix', {m:round(v*1000/sum(map(len,results.values())),3) for m,v in times.items()})
    (D0/'traces.json').write_text(json.dumps(traces));(D0/'results.json').write_text(json.dumps(results))
if __name__=='__main__':
    with threadpool_limits(limits=1):evaluate()
