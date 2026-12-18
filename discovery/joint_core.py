"""Shared candidate value model, uncertainty, active checks and reusable procedures."""
import numpy as np
from forma.paths import STATE,HOME,read,seal,key,require
D=HOME/"results/joint-v1"
P=STATE/"joint-v1"
def features(belief,alternative,confidence,support,similarity,cost):
    # All arguments are unit-scaled estimates made before an observation.
    b,a,c,s,h,d=np.broadcast_arrays(*map(lambda v:np.asarray(v,float),
                                     (belief,alternative,confidence,support,similarity,cost)))
    return np.stack([np.ones_like(b),b,a,c,s,h,d,a-b,abs(a-b),b*c,a*c,b*h,a*h,b*s,a*s,
                     (1-c)*h,(1-c)*s,b*b,a*a],-1)

class Core:
    def __init__(self,state=None):
        self.A=np.eye(19)*8
        self.b=self.A[:,1].copy()
        self.n=0
        self.history={}
        if state is not None:
            self.A=np.asarray(state["matrix"],float)
            self.b=np.asarray(state["target"],float)
            self.n=state["n"]
            self.history={k:list(v)for k,v in state["history"].items()}
        self.cache=None
    def export(self):
        return dict(matrix=self.A.tolist(),target=self.b.tolist(),n=self.n,history=self.history)
    def predict(self,x):
        if self.cache is None:
            cov=np.linalg.inv(self.A)
            self.cache=cov,cov@self.b
        cov,w=self.cache
        return x@w,np.sqrt(np.maximum(0,(x@cov*x).sum(-1)))
    def observe(self,x,y,weight=1):
        x=np.atleast_2d(x)
        y=np.atleast_1d(y).astype(float)
        require(len(y)==len(x) and np.isfinite(x).all() and ((0<=y)&(y<=1)).all(),"invalid evidence")
        self.A+=weight*(x.T@x)
        self.b+=weight*(x.T@y)
        self.n+=len(x)
        self.cache=None
    def prior(self,name,default=.5):
        hit,n=self.history.get(name,(0,0))
        return (hit+4*default)/(n+4),n/(n+4)
    def remember(self,name,reward):
        item=self.history.setdefault(name,[0.,0])
        item[0]+=float(reward)
        item[1]+=1
    def order(self,x,explore=True):
        pred,sigma=self.predict(x)
        return np.argsort(-(pred+(.15*sigma if explore else 0)),kind="stable")
    def check(self,remaining,context):
        # Expected immediate falsification, plus information under sparse evidence.
        def value(i):
            p,c=self.prior(context(i),.5)
            return 1-p+.2*(1-c)
        return max(remaining,key=value)
    def checkpoint(self,file,parent):
        record=dict(parent=parent,state=self.export())
        seal(file,record)
        return key(record)
