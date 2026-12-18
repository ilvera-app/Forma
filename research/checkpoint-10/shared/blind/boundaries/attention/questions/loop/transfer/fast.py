from base import *
from engine import ask_score,switch,posterior
class Fast(World):
    def __init__(self,d,mem=()):
        super().__init__(d,mem)
        self.lookup=(.06/.94)**np.arange(33)
        self.penalty=(self.cost*.0001).astype('f')
        assert self.cost.max()<10000
        self.columns=self.H.T.astype(np.int8,order='C')
        self.packed=np.packbits(self.L.astype('B'),axis=1)
        self.guardsPacked=np.packbits(self.G.astype('B'),axis=1)
    def invent(self,I,y):
        G=self.G[:,I]
        mismatch=(self.L[:,I]!=y).astype('f')
        aerr=G@mismatch.T
        berr=mismatch.sum(1)-aerr
        left=(aerr+self.penalty).argmin(1);right=(berr+self.penalty).argmin(1)
        eligible=np.flatnonzero((left!=right)&(G.min(1)!=G.max(1)))
        seen=set();out=[]
        for k in eligible:
            a,b=left[k],right[k]
            key=((self.guardsPacked[k]&self.packed[a])|(~self.guardsPacked[k]&self.packed[b])).tobytes()
            if key in seen or key in self.keys:continue
            seen.add(key)
            expr=switch(self.guards[k],self.leaves[a],self.leaves[b])
            out.append((int(aerr[k,a]+berr[k,b]),len(str(expr)),expr,key))
        out.sort(key=lambda t:t[:2])
        return [(n,c,e,np.unpackbits(np.frombuffer(key,dtype='B')).astype('f')) for n,c,e,key in out[:32]]
    def episode(self,observe,mode='loop',retrieve=None):
        assert mode=='loop'
        I=[];y=[];pobs=[]
        err=np.zeros(len(self.H),np.int8)
        def weights():
            m=err.min();w=self.lookup[err-m]
            return (w/w.sum()).astype('f')
        def ask(i,p):
            bit=observe(i);I.append(int(i));y.append(bit)
            pobs.append(float(p if bit else 1-p))
            np.add(err,self.columns[i]^bit,out=err)
        node=0
        for _ in range(8):
            i=self.tree[node]
            ask(i,weights()@self.H[:,i]);node=2*node+1+y[-1]
        mask=np.zeros(192,bool)
        def select(H,w,mode):
            score=ask_score(H,w,mode)
            score[mask]=-1
            j=int(score.argmax());mask[j]=True
            ask(1152+j,w@H[:,j])
        for _ in range(8):select(self.candidates,weights(),'split')
        err0=int(err.min())
        surprise=bool(min(pobs)<.15 or err0>0)
        if retrieve is not None:
            self=retrieve(self,I,y)
            err=(self.H[:,I]!=y).sum(1).astype(np.int8)
        proposals=self.invent(I,y) if surprise else []
        if proposals:
            sub=np.stack([r[-1][1152:1344] for r in proposals])
            fit=np.array([a[0] for a in proposals])
            factor=(.06/.94)**(fit-fit.min())
            H=np.vstack([self.candidates,sub])
        for _ in range(8):
            w=weights()
            if proposals:
                v,_=posterior(sub,np.array(I[16:],int)-1152,y[16:])
                v=v*factor;v/=v.sum()
                select(H,np.concatenate((w*.5,v*.5)).astype('f'),'transfer')
            else:select(self.candidates,w,'split')
        final=self.invent(I,y) if surprise else []
        miss=int(err.min());w=weights()
        for j in range(1344,1352):ask(j,w@self.H[:,j])
        accepted=False;failure=None;rule=None
        if final:
            _,_,rule,val=final[0]
            assert np.array_equal(val,oracle(rule,self.X))
            bad=np.flatnonzero(val[I]!=y)
            accepted=not len(bad)
            if not accepted:failure=int(bad[0])
        return dict(I=I,y=y,surprise=surprise,least=min(pobs[:16]),initial_errors=err0,
            proposed=len(proposals),final=len(final),rule=rule,miss24=miss,
            validation=24,accept=accepted,first_error=failure)
def check():
    logs=read(ROOT/'logs.json')['learned-loop']
    for d,mem in archive().items():
        w=Fast(d,mem)
        for i,(_,_,_,k,e) in enumerate(batch()):
            if k!=d:continue
            ep=run(w,e)
            assert ep==logs[str(i)],(i,ep,logs[str(i)])
    print('88 full records match')
if __name__=='__main__':
    with threadpool_limits(limits=1):check()
