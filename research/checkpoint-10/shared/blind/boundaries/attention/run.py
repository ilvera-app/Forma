from core import *
import pickle
from threadpoolctl import threadpool_limits

def policy(name,F,model,rng):
    if model is not None:return -model.predict(F)
    if name=='random':return rng.random(len(F))
    if name=='cheap':return -F[:,0]
    if name=='legacy':return F[:,5]
    if name=='side':return F[:,4]
    if name=='density':return F[:,6]
    if name=='cost':return F[:,7]
    raise ValueError(name)
def play(examples,name,model=None):
    rng=np.random.default_rng(128)
    state=[(np.zeros_like(n),np.zeros_like(n)) for n,M,t,y in examples]
    pending=list(range(len(state)))
    price=np.zeros(len(state),int)
    while pending:
        batch=[];queries=[]
        for i in pending:
            n,M,t,_=examples[i]
            answer,ids,F=visible(n,M,t,*state[i])
            if ids is None:
                assert np.array_equal(answer,outcome(examples[i]))
                continue
            batch.append(F);queries.append((i,ids))
        if not batch:break
        score=policy(name,np.vstack(batch),model,rng)
        offset=0;pending=[]
        for i,ids in queries:
            j=ids[score[offset:offset+len(ids)].argmax()]
            offset+=len(ids);pending.append(i)
            n,M,t,y=examples[i];a,b=state[i]
            assert a[j]+b[j]==0
            price[i]+=n[j];a[j]=y[j];b[j]=n[j]-y[j]
    return price
def load():
    for line in (A/'frozen.txt').read_text(encoding='utf-8-sig').splitlines()[3:]:
        f,digest=line.split()
        assert hashlib.sha256((A/f).read_bytes()).hexdigest()==digest
    return {str(k):pickle.loads((A/f'model{k}.pkl').read_bytes()) for k in (32,256,1338)}
def suite(tag,pairs,models):
    for t,extra in [(16,False),(8,False),(24,False),(16,True)]:
        examples=[example(a,b,t,extra) for a,b in pairs]
        cost={};timing={}
        print(tag,t,'xor' if extra else 'standard',flush=True)
        for name in ['legacy','cheap','side','density','cost','random',*models]:
            start=time.perf_counter()
            cost[name]=play(examples,name,models.get(name))
            timing[name]=round(time.perf_counter()-start,3)
        cost['oracle']=np.array([teacher(e)[0] for e in examples])
        assert all((v>=cost['oracle']).all() for v in cost.values())
        print('reads', {k:int(v.sum()) for k,v in cost.items()})
        print('seconds',timing)
        if tag=='fresh' and t==16 and not extra:
            boot=np.random.default_rng(82).integers(len(pairs),size=(5000,len(pairs)))
            for name,v in cost.items():
                diff=cost['1338']-v
                print('full minus',name,'mean',round(diff.mean(),4),'95%',np.quantile(diff[boot].mean(1),[.025,.975]),'wins ties losses',*[int(u.sum()) for u in (diff<0,diff==0,diff>0)])
        np.savez(A/f'{tag}{t}_{int(extra)}.npz',**cost)
        print(flush=True)
if __name__=='__main__':
    models=load()
    with threadpool_limits(limits=1):
        fresh=np.load(A/'fresh.npy')
        suite('fresh',list(zip(fresh[::2],fresh[1::2])),models)
        rows=np.load(D/'eval.npz')['rows']
        suite('archive',list(zip(rows,np.roll(rows,1,axis=0))),models)
