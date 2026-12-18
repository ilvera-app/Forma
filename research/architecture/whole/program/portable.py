"""Single-query inference from plain numeric tensors. No training runtime or label access."""
import os
for k in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):os.environ[k]='1'
from ground import D,RAW,inputs,load,sha,np,FIELDS
from scipy.special import ndtr,softmax,logsumexp
import math
NAME='shared-1127-12-8-144'
def input_view(question,table,vocabulary):
    f,bank=inputs(question,table,vocabulary)
    arrays={k:np.asarray(f[k],dtype=t).reshape(-1,w) for k,(w,t) in FIELDS.items()}
    arrays['edge']=arrays['edge'].reshape(len(arrays['c']),len(arrays['q']),12)
    return arrays,bank

def layout(columns,bank,target,terms):
    field,agg=divmod(int(target),6)
    return dict(sel=field,agg=agg,conds=sorted([[int(columns[k//3]),int(k%3),bank[k//3]] for k in terms]))

def choices(scores,slots,k=8):
    """Top k complete alternatives, evaluated in field order using Python doubles."""
    if type(k)!=int or not 1<=k<=64:raise ValueError('bad alternative budget')
    sel,val,num=scores
    grouped=[[] for _ in sel]
    for j,c in enumerate(slots):
        grouped[c].extend((float(x),3*j+i)for i,x in enumerate(val[j])if np.isfinite(x))
    prob=np.full((2,5),-np.inf)
    prob[0,0]=0.
    seq={(False,0):[(0.,-1,())]}
    for c,filters in enumerate(grouped):
        projection=[(float(v),6*c+i)for i,v in enumerate(sel[c])if np.isfinite(v)]
        new=prob.copy()
        new[1]=np.logaddexp(new[1],prob[0]+logsumexp([x[0]for x in projection]))
        if filters:
            new[:,1:]=np.logaddexp(new[:,1:],prob[:,:-1]+logsumexp([x[0]for x in filters]))
        prob=new
        filters=sorted(filters,reverse=True)[:k]
        nxt={state:list(v) for state,v in seq.items()}
        for (used,count),values in seq.items():
            if not used:
                nxt.setdefault((True,count),[]).extend((s+x,i,ids)for s,_,ids in values for x,i in projection)
            if count<4 and filters:
                nxt.setdefault((used,count+1),[]).extend((s+x,j,ids+(i,))for s,j,ids in values for x,i in filters)
        seq={state:sorted(v,reverse=True)[:k]for state,v in nxt.items()}
    z=float(logsumexp(prob[1]+num))
    top=sorted(((s+float(num[t]),j,idx)for (used,t),v in seq.items()if used for s,j,idx in v),reverse=True)[:k]
    return z,top

class Compact:
    def __init__(self):
        header=load(D/'portable.json')
        if header['name']!=NAME or sha(RAW/'portable.npz')!=header['weights'] or sha(RAW/'vocab.json')!=header['vocabulary']:
            raise ValueError('unbound weights')
        if sha(D/'ground.py')!=header['ground']or sha(D/'portable.py')!=header['implementation']:raise ValueError('reader changed')
        self.version=sha(D/'portable.json')
        self.vocab=load(RAW/'vocab.json')
        with np.load(RAW/'portable.npz',allow_pickle=False)as f:self.w={k:f[k]for k in f.files}
    def raw(self,f):
        w=self.w
        def lin(k,x):
            return x@w[k+'.weight'].T+w[k+'.bias']
        def norm(k,x):
            y=(x-x.mean(-1,keepdims=True))/np.sqrt(x.var(-1,keepdims=True)+1.e-5)
            return y*w[k+'.weight']+w[k+'.bias']
        def tokens(ids):
            return np.concatenate([w['embed.word.weight'][ids[:,0]],w['embed.sub.weight'][ids[:,1:]].reshape(len(ids),16)],axis=1)
        def gelu(y):return y*ndtr(y)
        def input_layer(k,x,y):
            return gelu(norm(k+'.1',lin(k+'.0',np.concatenate([x,y],axis=-1))))
        def head(k,x):
            return lin(k+'.'+('2' if k=='select_count'else '3'),gelu(lin(k+'.0',x)))
        edge=f['edge']
        hlen=f['hlen'].ravel()
        avg=np.add.reduceat(tokens(f['hid']),np.r_[0,np.cumsum(hlen[:-1])],axis=0)/hlen[:,None].astype('f')
        h=input_layer('header',avg,f['c'])
        q=input_layer('token',tokens(f['qid']),f['q'])
        for j,dil in enumerate((1,2)):
            k='conv.'+str(j)
            ext=np.pad(q,((dil,dil),(0,0)))
            col=np.concatenate([ext[s:s+len(q)]for s in (0,dil,2*dil)],axis=-1)
            y=col@w[k+'.weight'].transpose(0,2,1).reshape(48,-1).T+w[k+'.bias']
            q=q+gelu(y)
        q=norm('norm',q)
        values=lin('msg',q).reshape(len(q),4,12)
        coarse=softmax(lin('focus',q),axis=0)
        overview=(coarse[:,:,None]*values).sum(0).ravel()
        rel=lin('to_query',q)[None]+lin('to_slot',h)[:,None]+lin('link',edge)
        weights=softmax(lin('score',np.tanh(rel)),axis=1)
        focus=np.einsum('cqh,qhd->chd',weights,values).reshape(len(h),48)
        context=np.concatenate([h,focus,np.tile(overview,(len(h),1))],axis=1)
        out=head('action',np.concatenate([context,edge.max(1)],axis=1))
        count=head('select_count',np.concatenate([overview,h.mean(0),focus.mean(0)]))
        col,a,b=f['ptr'].T
        padded=np.pad(q,((1,1),(0,0)))
        val=head('condition',np.concatenate([context[col],f['v'],padded[a],.5*(q[a]+q[b]),padded[b+2]],axis=1))
        numeric=f['c'][:,0]>0
        out[~(numeric[:,None]|np.array([True,False,False,True,False,False]))]=-np.inf
        val[~(numeric[col,None]|np.array([True,False,False]))]=-np.inf
        return out,val,count
    def predict(self,question,table,limit=8):
        f,bank=input_view(question,table,self.vocab)
        scores=self.raw(f)
        cols=f['ptr'][:,0]
        z,top=choices(scores,cols,limit)
        return [dict(plan=layout(cols,bank,target,terms),score=s,probability=math.exp(min(0.,s-z)))
                for s,target,terms in top]
