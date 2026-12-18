from actions import *
from report import compare
def run():
    tick=time.perf_counter();jobs,dev=cache();rng=np.random.default_rng(42)
    episodes={l:episode((l,s,q),rng.choice(len(q[2]),min(len(q[2]),64),replace=False))[:2] for l,s,q in dev}
    by=defaultdict(list);counts=[]
    for k,tr,val,te in folds(jobs,dev):
        source=tr+val
        fam=sorted(set(l[0] for l,s,q in source));random.Random(729+k).shuffle(fam)
        test=[episode(j) for j in te];allx=np.vstack([e[0] for e in test])
        for frac in [.1,.33,1]:
            subset=set(fam[:round(len(fam)*frac)])
            train=[j for j in source if j[0][0] in subset]
            n=Counter(l[0] for l,s,q in train)
            xs=[];ys=[];weights=[]
            for l,s,q in train:
                x,y=episodes[l];xs.append(x);ys.append(y);weights.extend([1/(len(x)*n[l[0]])]*len(x))
            X=np.vstack(xs);Y=np.vstack(ys)
            counts.append((frac,len(subset),len(X)))
            for residual in [False,True]:
                m=ExtraTreesRegressor(n_estimators=48,min_samples_leaf=24,max_depth=14,n_jobs=1,random_state=707)
                p=X[:,24:25]
                m.fit(X,Y-p*(1-p)*int(residual),sample_weight=weights)
                p=allx[:,24:25];estimated=m.predict(allx)+p*(1-p)*int(residual)
                offset=0
                for (l,s,q),(state,loss,pred) in zip(te,test):
                    p=pred[:,0];assert np.allclose(p,state[:,24])
                    c=len(p);cost=np.array([0,.002,.002,.002])
                    ids=np.c_[estimated[offset:offset+c]+cost,np.full(c,.1)].argmin(1)
                    offset+=c
                    score=np.c_[loss+cost,np.full(c,.1)][np.arange(c),ids].mean()
                    threshold=np.where(p*(1-p)<=.1,loss[:,0],.1).mean()
                    for hard in [False,True]:
                        if not hard or np.ptp(q[2]):
                            by[hard,frac,residual,l[0]].append((score,threshold,np.mean(ids!=4)))
        print(k,round(time.perf_counter()-tick,2),flush=True)
    print('training sizes',counts)
    for hard in [False,True]:
        for res in [False,True]:
            for frac in [.1,.33,1]:
                d={g:np.mean(v,axis=0) for (a,b,c,g),v in by.items() if (a,b,c)==(hard,frac,res)}
                print('hard',hard,'residual',res,frac,'loss threshold coverage',np.mean(list(d.values()),axis=0),'delta',compare({g:u[0] for g,u in d.items()},{g:u[1] for g,u in d.items()}))
if __name__=='__main__':run()

