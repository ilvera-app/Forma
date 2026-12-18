"""Exploratory controls after scoring. Compare less structured messages and equal evidence."""
from learn import read, Thought, np, torch, nn, time
def run():
    X,E,t,Y,tr,va,te,gid=read()
    A=E.astype(np.float32)/15
    deg=A.sum(2,keepdims=True)
    identity=np.eye(16,dtype=np.float32)[None,:,:]
    # Preserve how many matching outputs each node has. Erase who matches.
    own=deg*identity
    spread=deg*(1-identity)/15
    same=(X[:,:,None,:]==X[:,None,:,:]).all(-1)
    proxy=(same.astype(np.float32)-identity)/15
    i,j=np.triu_indices(16,1)
    flat=np.column_stack([E[:,i,j],X.mean(1)]).astype(np.float32)
    y=torch.from_numpy(Y)
    metrics={}
    def report(key,p):
        v=((p-Y[te])**2).mean(2)
        per=np.stack([v[gid==g].mean(0) for g in np.unique(gid)])
        metrics.setdefault(key,[]).append(per)
        print(key,*np.round(per.mean(0),6),round(float(per.mean()),6),flush=True)
    print('proxy disagreement fraction',np.mean(same[:,i,j][te]!=E[:,i,j][te]))
    # Direct string metadata combined with raw equality for a stronger instrumented linear reader.
    z=np.column_stack([flat,t]).astype(float)
    z=(z-z[tr].mean(0))/np.maximum(z[tr].std(0),1e-6)
    tar=Y[tr].reshape(tr.sum(),-1).astype(float);m=tar.mean(0)
    W=np.linalg.solve(z[tr].T@z[tr]+np.eye(z.shape[1])*10,z[tr].T@(tar-m))
    report('flat+type',(m+z[te]@W).reshape(-1,2,128).clip(0,1))
    for seed in [11,22,33]:
        for label,edges in [('one',A),('own',own),('spread',spread),('proxy',proxy),('mlp',None)]:
            torch.manual_seed(seed)
            if edges is None:
                model=nn.Sequential(nn.Linear(flat.shape[1],16),nn.Tanh(),nn.Linear(16,256),nn.Sigmoid())
                xx=torch.from_numpy(flat)
                def pred(ix):return model(xx[ix]).reshape(-1,2,128)
            else:
                model=Thought(16,1,2)
                x=torch.from_numpy(X);e=torch.Tensor(edges)
                def pred(ix):return model(x[ix],e[ix])
            opt=torch.optim.Adam(model.parameters(),lr=.009)
            gen=np.random.default_rng(seed)
            for _ in range(400):
                ix=gen.choice(np.flatnonzero(tr),192,replace=False)
                loss=(pred(ix)-y[ix]).square().mean()
                opt.zero_grad();loss.backward();opt.step()
            with torch.no_grad():report(label,pred(te).numpy())
    boot=np.random.default_rng(2026).integers(len(set(gid)),size=(10000,len(set(gid))))
    m={k:np.mean(v,axis=0,dtype=float) for k,v in metrics.items()}
    for key,v in m.items():
        d=(v-m['one']).mean(1)
        print('summary',key,*np.round(v.mean(0),6),round(v.mean(),6),'minus one',round(d.mean(),6),'interval',np.quantile(d[boot].mean(1),[.025,.975]))
if __name__=='__main__':run()
