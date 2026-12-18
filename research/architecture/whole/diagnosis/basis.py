"""A probability law over test outcomes conditional only on the anonymous matrix."""
import numpy as np
from scipy.special import expit,logsumexp
from scipy.sparse import csr_matrix
from scipy.optimize import minimize
import math
from collections import Counter

def unique(a):
    rows=np.packbits(a,axis=1)
    groups={}
    inverse=np.empty(len(rows),dtype=int)
    reps=[]
    for i,b in enumerate(map(bytes,rows)):
        if b not in groups:
            groups[b]=len(groups)
            reps.append(i)
        inverse[i]=groups[b]
    return np.asarray(reps),inverse,np.bincount(inverse,minlength=len(groups))

def scale(features):
    v=np.column_stack(features).astype(float)
    v=(v-v.mean(0))/v.std(0).clip(min=.2)
    return np.column_stack([np.ones(len(v)),v.clip(-5,5)])

class Basis:
    def __init__(self,x):
        if x.ndim!=2 or min(x.shape)<1 or not np.isin(x,[0,1]).all():raise ValueError('incomplete outcomes')
        n,d=x.shape
        rows,ri,rn=unique(x)
        cols,ci,cn=unique(x.T)
        use=cols[x[:,cols].any(0)]
        self.source=use
        valid=x[:,cols].any(0)
        self.n=n;self.d=d;self.m=len(use)
        self.repeat=cn[valid].astype(float)
        self.noop=int(cn[~valid].sum())
        self.groups=ri
        self.row_counts=rn
        self.a=csr_matrix(x[:,use],dtype=float)
        self.dense=self.a.toarray().astype(bool)
        self.active=np.ravel(self.a.sum(1))
        self.mass=np.ravel(self.a.sum(0))
        self.weight=self.a@self.repeat
        self.decay=self.a@(1./self.mass)
        self.rare=self.a@(self.repeat/self.mass)
        self.loose=self.a@(1./np.sqrt(self.mass))
        self.priv=self.a@(self.mass==1).astype(float)
        self.cofail=self.a@(self.mass/self.n)
        self.many=rn[ri].astype(float)
        self.r=scale([(self.active>0).astype(float),np.log1p(self.active),np.log1p(self.weight),np.log1p(self.rare),
            np.log1p(self.decay),np.log1p(self.priv),np.log1p(self.cofail),np.log1p(self.many)])
        self.rh=np.column_stack([self.r[:,:4],self.r[:,5],self.r[:,-1]])
        # Profile of the reached tests of each latent cause, aggregated without identifiers.
        if self.m:
            agg=self.a.T@self.r/self.mass[:,None]
            self.c=scale([np.log1p(self.mass),np.log1p(self.repeat),self.mass/n,
                (self.mass==1).astype(float),*agg[:,[2,3,5,8]].T])[:,1:]
        else:
            self.c=np.zeros((0,8))
        assert self.c.shape==(self.m,8)
        self.rbase=-math.log(max(1,n-1))
        self.uniform=np.zeros(self.m)
        self.baseprior=.5*np.log(self.repeat)
    def summary(self):
        return dict(n=self.n,d=self.d,types=self.m,no_effect=self.noop,profiles=len(self.row_counts),
                    zero_rows=int((self.active==0).sum()),edges=self.a.nnz)

REGIMES=np.array([.15,.66,.985])
OFFSET=np.log(REGIMES/(1.-REGIMES))
U=9; V=6; F=8; T=len(OFFSET)
P=U+V+F+T+1

class Law:
    def __init__(self,basis,w,kind='full'):
        self.space=b=basis
        if kind not in ('full','row','fixed','prior','fidelity'):raise ValueError(kind)
        self.kind=kind
        self.group=kind!='row' and b.m>0
        self.usens=kind in ('full','fidelity')
        self.uprior=kind in ('full','prior')
        self.uroot=kind!='fixed'
        w=np.asarray(w,dtype=float)
        if w.shape!=(P,)or not np.isfinite(w).all():raise ValueError('invalid model')
        self.w=w
        u=w[:U] if self.uroot else np.zeros(U)
        v=w[U:U+V]if self.usens else np.zeros(V)
        c=w[U+V:U+V+F]if self.uprior else np.zeros(F)
        z=w[-1]if self.uprior else 0.
        t=w[-T-1:-1]if self.uprior else np.zeros(T)
        self.b=b.rbase+b.r@u
        self.g=(b.rh@v)[:,None]+OFFSET[None,:]
        self.bg=expit(self.b)
        self.rho=expit(self.g)
        self.success=self.bg[:,None]+(1-self.bg[:,None])*self.rho
        if self.group:
            self.lgroup=-np.logaddexp(0.,z-2.)
            self.loutside=-np.logaddexp(0.,2.-z)
            q=b.baseprior+b.c@c
            self.lm=q-logsumexp(q)
            self.lt=t-logsumexp(t)
            self.prior=self.lgroup+self.lm[:,None]+self.lt[None,:]
        else:
            self.loutside=0.
            self.prior=np.zeros((0,T))
        a=-np.logaddexp(0.,-self.b)
        h=-np.logaddexp(0.,self.b)
        dn=-np.logaddexp(0.,self.g)
        up=np.logaddexp(a[:,None],h[:,None]-np.logaddexp(0.,-self.g))
        self.off=np.stack([h,a],axis=1)
        self.delta=np.stack([dn,up-a[:,None]],axis=1)
    def posterior(self,observations):
        seen={}
        for i,k in observations:
            if i in seen:raise ValueError('same test supplied twice')
            if not (isinstance(i,(int,np.integer)) and 0<=i<self.space.n and k in (0,1)):raise ValueError('invalid reading')
            seen[i]=int(k)
        w=self.prior.copy()
        for i,y in seen.items():
            if self.group:w[self.space.dense[i]]+=self.delta[i,y]
        return self.normalize(w)
    def normalize(self,w):
        if not self.group:return np.zeros_like(w),1.
        z=np.logaddexp(logsumexp(w),self.loutside)
        return np.exp(w-z),float(np.exp(self.loutside-z))
    def predict(self,weight):
        if not self.group:return self.bg.copy()
        active=self.space.a@weight
        pred=self.bg+(active*(self.success-self.bg[:,None])).sum(1)
        if pred.min()<-1.e-10 or pred.max()>1.+1.e-10:raise ArithmeticError('normalization')
        return pred.clip(0.,1.)
    def select(self,size,initial=()):
        """Order until the first hit. A miss is the only continuation before that hit."""
        w=self.prior.copy()
        observed=set()
        for i,y in initial:
            if i in observed or not 0<=i<self.space.n or y not in (0,1):raise ValueError('duplicate or invalid observation')
            observed.add(i)
            if self.group:w[self.space.dense[i]]+=self.delta[i,y]
        out=[]
        for _ in range(min(size,self.space.n-len(observed))):
            posterior,outside=self.normalize(w)
            risk=self.predict(posterior)
            risk[list(observed)]=-np.inf
            i=int(risk.argmax())
            observed.add(i)
            out.append(i)
            if self.group:w[self.space.dense[i]]+=self.delta[i,0]
        return out
    def likelihood(self,y):
        """Return log likelihood of one full world and exact gradients of every free parameter."""
        b=self.space
        assert y.shape==(b.n,)and y.dtype.kind in 'iu' and 0<=y.min()<=y.max()<=1
        rows=np.arange(b.n)
        base=float(self.off[rows,y].sum())
        grad=np.zeros(P)
        background=y-self.bg
        if not self.group:
            if self.uroot:grad[:U]=b.r.T@background
            return base,grad
        joint=self.prior+b.a.T@self.delta[rows,y,:]
        l=np.logaddexp(logsumexp(joint),self.loutside)
        post=np.exp(joint-l)
        if self.uprior:
            inside=post.sum()
            grad[-1]=(1-inside)-math.exp(self.loutside)
            grad[U+V:U+V+F]=b.c.T@(post.sum(1)-inside*np.exp(self.lm))
            grad[-T-1:-1]=post.sum(0)-inside*np.exp(self.lt)
        hit=(b.a@post)
        grad_log=(y[:,None]-self.success)/self.success.clip(min=1.e-200)
        if self.uroot:
            adj=hit*(grad_log*self.bg[:,None]-background[:,None])
            grad[:U]=b.r.T@(background+adj.sum(1))
        if self.usens:grad[U:U+V]=b.rh.T@(hit*self.rho*grad_log).sum(1)
        return base+float(l),grad

def objective(w,examples,kind,ridge,weight='positive'):
    value=.5*ridge*np.dot(w,w)
    g=ridge*w.copy()
    for b,y in examples:
        amount={'positive':max(int(y.sum()),1),'root':max(float(np.sqrt(y.sum())),1.),'full':1.}[weight]
        ll,grad=Law(b,w,kind).likelihood(y)
        value-=ll/amount
        g-=grad/amount
    assert np.isfinite(value)and np.isfinite(g).all()
    return value,g

def fit(data,kind,ridge=1.,weight='positive',steps=200):
    if kind=='fixed':return dict(weights=np.zeros(P).tolist(),steps=0,kind=kind)
    state=minimize(objective,np.zeros(P),args=(data,kind,ridge,weight),method='L-BFGS-B',jac=True,
                   bounds=[(-5.,5.)]*P,options=dict(ftol=1.e-10,gtol=1.e-6,maxiter=steps))
    assert state.success or state.nit==steps,state.message
    return dict(weights=state.x.tolist(),calls=int(state.nfev),steps=int(state.nit),loss=float(state.fun),
                converged=bool(state.success),max_abs_derivative=float(np.abs(state.jac).max()),
                ridge=ridge,weight=weight,kind=kind)
