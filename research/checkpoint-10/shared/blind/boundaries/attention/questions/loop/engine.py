from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from design import P,library,points,pool,np,json,time,oracle,hashlib,threadpool_limits
from bench import valid
from collections import Counter

def signature(a):return np.packbits(a.astype('B')).tobytes()
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def grids(d):
    x=pool(d)[0]
    rng=np.random.default_rng(76300+d)
    z=points(d,512+192+8+256,rng,set(map(tuple,x)))
    return z[:512],np.vstack([x,z[512:712]]),z[712:]
def atoms(d):
    out=[]
    for i in range(d):
        x='v'+str(i)
        out+=[x]
        for c in [0,1,-1,2]:
            out.extend([['Lt',x,c],['Eq',x,c],['Gt',x,c]])
        for j in range(i):
            y='v'+str(j)
            out.extend([[k,x,y] for k in ('Lt','Eq','Gt')])
    return out
def neg(e):return ['Not',e]
def switch(g,a,b):
    # Boolean return values with the same semantics in the interpreter and solver.
    if a==1 and b==0:return g
    if a==0 and b==1:return neg(g)
    if a==1:return ['Or',g,b]
    if b==0:return ['And',g,a]
    if a==0:return ['And',neg(g),b]
    if b==1:return ['Or',neg(g),a]
    return ['Or',['And',g,a],['And',neg(g),b]]
def table(expr,x):return np.array([oracle(e,x) for e in expr],np.float32)
def posterior(H,I,y):
    err=(H[:,I]!=y).sum(1)
    w=(.06/.94)**(err-err.min())
    return (w/w.sum()).astype('f'),int(err.min())
def ask_score(H,w,mode):
    p=w@H
    if mode=='split':return p*(1-p)
    # Expected reduction in variance across the next imagined experiments.
    q=.06+.88*p
    cov=((H[:,::6].T-p[::6,None])*w)@H
    return (cov**2).sum(0)/(q*(1-q))
class World:
    def __init__(self,d,mem=()):
        self.d=d;_,X,_=grids(d);self.X=X
        self.tree=json.loads((P/'trees.json').read_text())[str(d)]['synth']
        base=library(d)+list(mem)
        self.rules=base+list(map(neg,base))
        self.H=table(self.rules,X)
        self.guards=atoms(d);self.G=table(self.guards,X)
        short=[0,1]+self.guards+list(map(neg,self.guards))
        self.leaves=short+self.rules
        self.L=np.vstack([table(short,X),self.H])
        self.cost=np.array([len(str(a)) for a in self.leaves])
        self.keys=set(map(signature,self.H))
        self.candidates=self.H[:,1152:1344].copy()
    def invent(self,I,y):
        G=self.G[:,I]
        mismatch=(self.L[:,I]!=y).astype('f')
        aerr=G@mismatch.T
        berr=mismatch.sum(1)-aerr
        # Prefer shorter explanations on a tie, keeping the data loss primary.
        penalty=self.cost[None,:]*.0001
        left=(aerr+penalty).argmin(1);right=(berr+penalty).argmin(1)
        out=[];seen=set(self.keys)
        for k,(a,b) in enumerate(zip(left,right)):
            if a==b or G[k].min()==G[k].max():continue
            val=np.where(self.G[k],self.L[a],self.L[b])
            key=signature(val)
            if key in seen:continue
            seen.add(key)
            expr=switch(self.guards[k],self.leaves[a],self.leaves[b])
            out.append((int((val[I]!=y).sum()),len(str(expr)),expr,val))
        out.sort(key=lambda t:t[:2])
        return out[:32]
    def episode(self,observe,mode):
        I=[];y=[];pobs=[]
        def ask(i,p):
            assert i not in I
            bit=observe(i)
            I.append(int(i));y.append(bit);pobs.append(float(p if bit else 1-p))
        node=0
        for _ in range(8):
            i=self.tree[node]
            w,_=posterior(self.H,I,y)
            ask(i,w@self.H[:,i]);node=2*node+1+y[-1]
        for _ in range(8):
            w,_=posterior(self.H,I,y)
            score=ask_score(self.candidates,w,'split')
            score[np.array(I[8:],int)-1152]=-1
            j=int(score.argmax());ask(1152+j,w@self.candidates[:,j])
        w,err=posterior(self.H,I,y)
        surprise=bool(min(pobs)<.15 or err>0)
        search=mode=='always' or (mode!='archive' and surprise)
        proposals=self.invent(I,y) if search else []
        if proposals:
            sub=np.stack([r[-1][1152:1344] for r in proposals])
        rng=np.random.default_rng(8001+self.d)
        for _ in range(8):
            w,_=posterior(self.H,I,y)
            if proposals:
                v,_=posterior(sub,np.array(I[16:],int)-1152,y[16:])
                fit=np.array([a[0] for a in proposals])
                v=v*(.06/.94)**(fit-fit.min());v/=v.sum()
                H=np.vstack([self.candidates,sub]);weights=np.r_[w*.5,v*.5].astype('f')
                score=ask_score(H,weights,'transfer') if mode!='random' else rng.random(192)
            else:
                H=self.candidates;weights=w
                score=ask_score(H,w,'split')
            score[np.array(I[8:])-1152]=-1
            j=int(score.argmax());ask(1152+j,weights@H[:,j])
        final=self.invent(I,y) if search else []
        chosen=final[0] if final else None
        before=len(I)
        w,miss=posterior(self.H,I,y)
        for j in range(1344,1352):ask(j,w@self.H[:,j])
        accepted=False;failure=None;rule=None
        if chosen:
            _,_,rule,val=chosen
            assert np.array_equal(val,oracle(rule,self.X))
            bad=np.flatnonzero(val[I]!=y)
            accepted=not len(bad)
            if not accepted:failure=int(bad[0])
        return dict(I=I,y=y,surprise=surprise,least=min(pobs[:16]),initial_errors=err,
            proposed=len(proposals),final=len(final),rule=rule,miss24=miss,
            validation=before,accept=accepted,first_error=failure)
def feedback(world,e,mode):
    def observe(i):return int(oracle(e,world.X[i:i+1])[0])
    return world.episode(observe,mode)
def develop():
    source=json.loads((P/'all.json').read_text())
    memory={};events=[]
    for d in range(2,6):
        w=World(d)
        saved=[];known=set(w.keys)
        for i,(_,_,_,k,e) in enumerate(source):
            if k!=d:continue
            log=feedback(w,e,'loop')
            events.append([i,log])
            if log['accept']:
                rule=log['rule'];key=signature(oracle(rule,w.X))
                if key not in known:
                    saved.append([i,rule]);known.add(key)
        memory[d]=saved
        print(d,'saved',len(saved),flush=True)
    (ROOT/'events.json').write_text(json.dumps(events))
    (ROOT/'provisional.json').write_text(json.dumps(memory))
if __name__=='__main__':
    with threadpool_limits(limits=1):develop()
