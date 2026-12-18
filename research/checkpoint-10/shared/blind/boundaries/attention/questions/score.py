from design import *
from collections import Counter

def pairs(d):
    excluded=set(map(tuple,pool(d)[0]))
    excluded.update(map(tuple,points(d,512,np.random.default_rng(1171+d),excluded)))
    rng=np.random.default_rng(86623+d)
    start=[];end=[]
    while len(start)<256:
        x=tuple(points(d,1,rng)[0]);u=list(x);j=rng.integers(d)
        u[j]=int(rng.choice([0,1,-1,int(rng.integers(-48,49))]));y=tuple(u)
        if x==y or x in excluded or y in excluded:continue
        start.append(x);end.append(y);excluded.update([x,y])
    return np.array(start+end)
def run(trees,cases):
    R=np.zeros((len(cases),len(methods),2,4))
    trace={}
    for d in range(2,6):
        X,origin,H,_=tasks(d)
        Q=pairs(d)
        lib=library(d)
        base=np.stack([oracle(e,Q) for e in lib])
        future=np.vstack([base,1-base]).astype('f')
        flip=np.abs(future[:,:256]-future[:,256:])
        for i,(_,_,_,k,e) in enumerate(cases):
            if k!=d:continue
            log={}
            for j,name in enumerate(methods):
                nodes=trees[str(d)][name]
                w=np.ones(len(H),dtype=float)/len(H)
                node=0;asked=[];pred=[]
                for b in range(8):
                    idx=nodes[node]
                    assert idx not in [r[0] for r in asked]
                    label=int(oracle(e,X[idx:idx+1])[0])
                    asked.append([idx,label])
                    w*=np.where(H[:,idx]==label,.94,.06);w/=w.sum()
                    node=2*node+1+label
                    if b in (3,7):
                        pred.append((w@future[:,:256],w@flip))
                log[name]=[asked,pred]
            # Scoring answers are only requested after all predictions.
            y=oracle(e,Q)
            target=[y[:256],y[:256]^y[256:]]
            trace[i]={}
            for j,name in enumerate(methods):
                asked,pred=log[name]
                trace[i][name]=asked
                for b in (0,1):
                    for z in (0,1):
                        val=pred[b][z]
                        R[i,j,b,z]=np.mean((val-target[z])**2)
                        R[i,j,b,2+z]=np.mean((val>.5)!=target[z])
    return R,trace

def report(R,cases,trace):
    packages=np.array([v[0] for v in cases])
    Z=np.stack([R[packages==p].mean(axis=0) for p in np.unique(packages)])
    print(len(R),len(Z),'conditions, packages',Counter(v[3] for v in cases))
    print('Brier, flip Brier, wrong, wrong flip')
    for j,m in enumerate(methods):
        print(m,Z[:,j].mean(0).round(6))
    ix=np.random.default_rng(522).integers(len(Z),size=(10000,len(Z)))
    for j,m in enumerate(methods[:-1]):
        d=Z[:,-1,1]-Z[:,j,1]
        print('synth minus',m,d.mean(0).round(6),'paired ranges',np.quantile(d[ix].mean(1),[.025,.975],axis=0).round(6),'wins',(d<0).sum(0))
    print('micro',R[:,:,1,0].mean(0))
    for k in range(2,6):
        X,orig,H,_=tasks(k)
        def key(x):
            x=x.astype(np.uint8)
            return min(np.packbits(x).tobytes(),np.packbits(1-x).tobytes())
        known={key(x) for x in H[:,:768].T}
        used=[idx for i,case in enumerate(cases) if case[3]==k for idx,y in trace[i]['synth']]
        print(k,'visits',len(used),'mutated',sum(j>=768 for j in used),'distinct novel splits',len({key(H[:,j]) for j in set(used)}-known))
def main():
    for line in (P/'frozen.txt').read_text(encoding='utf-8-sig').splitlines()[-3:]:
        f,digest=line.split();assert hashlib.sha256((P/f).read_bytes()).hexdigest()==digest
    cases=json.loads((P/'all.json').read_text())
    trees=json.loads((P/'trees.json').read_text())
    with threadpool_limits(limits=1):
        R,log=run(trees,cases);report(R,cases,log)
    np.save(P/'scores.npy',R)
    (P/'queries.json').write_text(json.dumps(log))
if __name__=='__main__':main()

