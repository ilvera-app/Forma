"""Policy training uses other families' old observations. Test actions are evaluated offline."""
from trial import *
from sklearn.ensemble import ExtraTreesRegressor
COST=[(.002,.1),(0.,.1),(.01,.1),(.002,.05),(.002,.2)]
def episode(job,subset=None):
    l,s,q=job;x,z,y,i,v=[e[:32] for e in s]
    if subset is not None:q=[e[subset] for e in q]
    u,b,t,j,_=q
    base=ridge(x,y,u)
    # Observable proximity and support disagreement, before any candidate is executed.
    d=((x[:,None,:]-u[None,:,:])**2).sum(axis=2)
    near=np.argsort(d,axis=0)[:5]
    rate=y[near].mean(axis=0)
    conflict=defaultdict(set)
    for row,target in zip(x,y):conflict[tuple(row)].add(target)
    state=np.c_[u,base,np.abs(base-.5),d.min(0),d.mean(0),rate,
                np.full((len(u),4),[y.mean(),len(set(v))/32,len(pairs(y,i))/32,sum(len(a)>1 for a in conflict.values())/32])]
    pred=np.c_[base,ridge(np.c_[x,z],y,np.c_[u,b]),tree(x,y,u),ridge(s[0][:128],s[2][:128],u)]
    return state,(pred-t[:,None])**2,pred
def main():
    tick=time.perf_counter();jobs,dev=cache();rng=np.random.default_rng(42)
    episodes={}
    for job in dev:
        l,s,q=job
        episodes[l]=episode(job,rng.choice(len(q[2]),min(len(q[2]),64),replace=False))[:2]
    allrows=[];hidden=[]
    for k,tr,val,te in folds(jobs,dev):
        source=tr+val
        counts=Counter(j[0][0] for j in source)
        X,Y,weights=[],[],[]
        for l,s,q in source:
            x,y=episodes[l];X.append(x);Y.append(y);weights.extend([1/(len(x)*counts[l[0]])]*len(x))
        policy=ExtraTreesRegressor(n_estimators=48,min_samples_leaf=24,max_depth=14,n_jobs=1,random_state=707)
        policy.fit(np.vstack(X),np.vstack(Y),sample_weight=weights)
        test=[episode(j) for j in te]
        scores=policy.predict(np.vstack([r[0] for r in test]));index=0
        for (l,s,q),(state,loss,pred) in zip(te,test):
            n=len(loss);expected=scores[index:index+n];index+=n
            for cost,abstain in COST:
                p=np.c_[expected+[0,cost,cost,cost],np.full(n,abstain)]
                actual=np.c_[loss+[0,cost,cost,cost],np.full(n,abstain)]
                choice=p.argmin(1)
                # Same risk estimator, limited to stay vs abstain or more vs abstain.
                stay=np.where(p[:,0]<=abstain,0,4);more=np.where(p[:,3]<=abstain,3,4)
                row=dict(label=l,variable=int(np.ptp(q[2])),cost=cost,abstain=abstain,n=n,
                    choices=np.bincount(choice,minlength=5).tolist())
                row['loss']={name:float(actual[:,i].mean()) for i,name in enumerate(['stay','detail','tree','more','abstain'])}
                row['loss']['random']=float(actual[:,:4].mean())
                for name,ids in [('policy',choice),('stay_or_skip',stay),('more_or_skip',more),('oracle',actual.argmin(1)),('force',p[:,:4].argmin(1))]:
                    row['loss'][name]=float(actual[np.arange(n),ids].mean())
                    row[name+'_cover']=float(np.mean(ids!=4))
                allrows.append(row)
                if (cost,abstain)==COST[0]:
                    # Each observed state gets two indistinguishable worlds with opposite labels.
                    blind=.5*(pred**2+(pred-1)**2)
                    blind=np.c_[blind+[0,cost,cost,cost],np.full(n,abstain)]
                    hidden.append([n,int(sum(choice==4)),float(blind[np.arange(n),choice].sum())])
        print(k,'seconds',round(time.perf_counter()-tick,2),flush=True)
    (D/'actions.json').write_text(json.dumps(allrows))
    n,u,e=np.sum(hidden,axis=0);print('blind skipped,loss',u/n,e/n)
if __name__=='__main__':main()

