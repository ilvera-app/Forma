"""Unsupervised baselines and a target-specific supervised model on the same observations."""
from basis import *
from scipy.sparse import csr_matrix
from scipy.special import comb
from scipy.stats import rankdata

def order(risk,k=None):
    v=np.argsort(-np.asarray(risk,dtype=float),kind='stable')
    return v[:k].tolist()
def additional(b,k,w=None):
    if w is None:w=b.repeat
    w=np.asarray(w,dtype=float)
    unused=w.copy()
    selected=[]
    for _ in range(min(k,b.n)):
        v=(b.a@unused)
        v[selected]=-np.inf
        if v.max()<=0:
            unused[:]=w
            v=b.a@unused
            v[selected]=-np.inf
        j=int(v.argmax());selected.append(j)
        unused[b.dense[j]]=0.
    return selected
def pair_split(b,classes,weight,reference):
    """Number of pairs in each remaining equivalence cell separated by a given test."""
    if not b.m:return np.zeros(b.n)
    width=int(classes.max()+1)
    group=csr_matrix((weight,(np.arange(b.m),classes[:b.m])),shape=(b.m,width))
    yes=b.a@group
    total=np.bincount(classes,weights=np.r_[weight,reference],minlength=width)
    return np.asarray(yes@total)-np.ravel(yes.multiply(yes).sum(1))
def diversity(b,k):
    classes=np.zeros(b.m+1,int)
    selected=[]
    for _ in range(min(k,b.n)):
        v=pair_split(b,classes,b.repeat,b.noop+1)
        v[selected]=-np.inf
        if v.max()<=0:
            classes[:]=0
            v=pair_split(b,classes,b.repeat,b.noop+1)
            v[selected]=-np.inf
        j=int(v.argmax());selected.append(j)
        _,classes=np.unique(2*classes+np.r_[b.dense[j],False],return_inverse=True)
    return selected

def margins(b,initial):
    indexes=[i for i,y in initial]; values=[y for i,y in initial]
    truth=np.array(values,dtype=bool)
    diffs=np.sum(b.dense[indexes]!=truth[:,None],axis=0)
    floor=min(diffs.min(initial=len(initial)),int(truth.sum()))
    candidates=(diffs==floor)
    present=candidates.astype(float)*b.repeat
    outside=(b.noop+1)*int(int(truth.sum())==floor)
    nearest=(b.a@present)/(present.sum()+outside)
    soft=np.exp(-2.*diffs)*b.repeat
    base=(b.noop+1)*np.exp(-2.*truth.sum())
    mixed=(b.a@soft)/(soft.sum()+base)
    if not np.any(truth):focus=np.zeros(b.n)
    else:
        pos=[j for j,y in initial if y]
        proto=b.dense[pos].astype(float)
        seen=b.a@proto.T
        total=(b.active[:,None]+b.active[pos][None,:]-seen)
        focus=(seen/total.clip(min=1.)).max(1)
    return {'hamming':nearest,'soft':mixed,'split':nearest*(1.-nearest),'neighbor':focus}

def static(b):
    return {'total':b.weight,'classes':b.active,'rare':b.rare,'uniform_rare':b.decay}
def priors(b,size):
    data={name:order(risk,size)for name,risk in static(b).items()}
    data['additional']=additional(b,size)
    data['unweighted']=additional(b,size,np.ones(b.m))
    data['singular']=additional(b,size,1./b.mass)
    data['diversity']=diversity(b,size)
    data['shuffle']=list(range(min(b.n,size)))
    return data

def observation(b):
    return additional(b,min(8,b.n-1))
def readings(b,y):
    idx=observation(b)
    return [(v,int(y[v]))for v in idx]
def data(b,seen=None):
    inputs=list(np.asarray(b.r[:,1:]).T)+[b.priv,b.active,b.weight,b.many,b.decay,b.rare,b.loose,b.cofail]
    inputs.extend([np.full(b.n,np.log1p(a)) for a in (b.n,b.m)])
    if seen is not None:
        crit=margins(b,seen)
        inputs.extend(list(crit.values()))
        inputs.append(np.full(b.n,sum(y for x,y in seen)))
    x=np.column_stack(inputs)
    return x

def learned(training,adaptive):
    from sklearn.ensemble import HistGradientBoostingClassifier
    xs,ys,wt=[],[],[]
    for b,y in training:
        seen=readings(b,y)if adaptive else None
        keep=np.ones(b.n,dtype=bool)
        if seen:keep[[i for i,v in seen]]=False
        x=data(b,seen)
        xs.append(x[keep]);ys.append(y[keep]);wt.append(np.full(int(keep.sum()),1./max(1.,y[keep].sum())))
    weights=np.concatenate(wt)
    net=HistGradientBoostingClassifier(l2_regularization=1.,max_iter=65,learning_rate=.075,max_leaf_nodes=12,
                                      min_samples_leaf=24,random_state=52481,early_stopping=False)
    return net.fit(np.concatenate(xs),np.concatenate(ys),sample_weight=weights/weights.mean())

def conditional(b,seen):
    h=margins(b,seen)
    v=static(b)
    return dict(**h,**v,shuffle=np.zeros(b.n))
