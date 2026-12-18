"""Follow-up. Test-only diagnostic, not used to fit or rank."""
from pathlib import Path
import runpy

d=runpy.run_path(str(Path(__file__).with_name('metacognition.py')))
import numpy as np
X,Y,te,g,e,p,q,models,features,wrong,pk=map(d.get,('X','Y','te','g','e','p','q','models','features','wrong','pk'))
for tag,x in [('8',d['cheap'][te]),('32',X[te])]:
    _,inv,counts=np.unique(x,axis=0,return_inverse=True,return_counts=True)
    inv=inv.ravel()
    sums=np.zeros((len(counts),Y.shape[1]))
    np.add.at(sums,inv,Y[te])
    mean=sums[inv]/counts[inv,None]
    print('views, signatures, largest group, empirical lower bound',tag,len(counts),max(counts),np.mean((Y[te]-mean)**2))
    if tag=='8':
        mix=np.array([np.any(g[inv==k]>0) and np.any(g[inv==k]<0) for k in range(len(counts))])
        print('rows sharing a signature with opposite gain sign',mix[inv].sum())
        print('near-endpoint mistakes with contradictory outcomes on identical cheap signatures',int((wrong&(mean>0)&(mean<1)).sum()))
        f=features(x,p[te])
        ix=np.flatnonzero(inv==np.argmax(counts))
        print('largest signature: equal comparisons, improved, worse, estimated error, min/max actual',int(x[ix[0]].sum()),(g[ix]>0).sum(),(g[ix]<0).sum(),models[0].predict(f[ix[:1]])[0],float(e[ix].min()),float(e[ix].max()))
        for i in [ix[e[ix].argmin()],ix[e[ix].argmax()]]:
            print('package, cheap loss, detailed loss',np.array(pk)[te][i],e[i],e[i]-g[i])

