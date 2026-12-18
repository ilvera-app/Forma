from compact import *
import compact
from bench import ops
# Object arithmetic remains the reference for unbounded or unsupported operands.
def bounded(e,X,bound):
    if isinstance(e,int):return e,abs(e)
    if isinstance(e,str):return X[:,int(e[1:])],bound
    k,*args=e
    parts=[bounded(t,X,bound) for t in args]
    a,u=parts[0]
    if k=='Not':return np.where(a==0,1,0),1
    if k in ('USub','UAdd'):return ops[k](a),u
    if k in ('And','Or'):
        r=parts[-1][0]
        for x,_ in parts[-2::-1]:
            r=np.where(x!=0,r,x) if k=='And' else np.where(x!=0,x,r)
        return r,max(v for _,v in parts)
    b,v=parts[1]
    if k in ('Lt','Gt','Eq','NotEq','GtE','LtE'):return np.asarray(ops[k](a,b),dtype=np.int64),1
    if k in ('Add','Sub'):limit=u+v
    elif k=='Mult':limit=u*v
    elif k in ('Mod','FloorDiv') and isinstance(args[1],int) and args[1]:limit=max(u,v)+1
    else:raise ValueError(k)
    if limit>=2**63:raise ValueError('overflow possible')
    return ops[k](a,b),limit

class Kernel:
    def __init__(self):self.current=None;self.slow=0
    def __call__(self,e,X):
        if self.current is not X:
            assert X.dtype==np.int64 and X.min()>-2**63
            self.bound=int(np.abs(X).max());self.current=X
        try:v,_=bounded(e,X,self.bound)
        except ValueError:
            self.slow+=1
            return oracle(e,X)
        return np.broadcast_to(np.asarray(v)!=0,(len(X),)).astype(np.uint8)

def build(w,Q):
    # Isolate kernel substitution to this single-threaded constructor.
    engine=Kernel()
    try:
        compact.oracle=engine
        bank=Compact(w,[('old',e) for e in library(w.d)],Q)
    finally:compact.oracle=oracle
    return bank,engine.slow

def inspect():
    from collections import defaultdict
    cases={tag:read(P/'all.json') if tag=='cross' else read(HERE/(tag+'.json')) for tag in ['validation','test','cross']}
    pred={tag:np.load(HERE/(tag+'-compact.npz')) for tag in cases}
    traces={tag:read(HERE/(tag+'-compact.json')) for tag in cases}
    results=defaultdict(list);setup=reference=0
    for d in range(2,6):
        w=Fast(d);Q=grids(d)[2];panel=table(w.rules,Q)
        t=time.perf_counter();bank,slow=build(w,Q);setup+=time.perf_counter()-t
        t=time.perf_counter();old=Compact(w,[('old',e) for e in library(d)],Q);reference+=time.perf_counter()-t
        assert old.items==bank.items
        for key in ['packed','f','cost','rank','owner']:
            np.testing.assert_array_equal(getattr(bank,key),getattr(old,key))
        print(d,len(bank.items),'fallback',slow,'scratch bytes before',nbytes(w),flush=True)
        for tag,data in cases.items():
            for i,(pkg,_,_,k,e) in enumerate(data):
                if d!=k:continue
                target=oracle(e,Q)
                packed=np.packbits(target)
                exact=((bank.f==packed).all(1)|(bank.f==~packed).all(1))
                p=pred[tag]
                stored=traces[tag][str(i)]['wide-nearest']
                episode,chosen=stored
                if tag!='cross':
                    y,ep=bank.predict(w,e,panel,Q)
                    assert episode==ep and bank.last.tolist()==chosen
                    np.testing.assert_array_equal(y,p['wide-nearest'][i])
                delta=((p['wide-nearest'][i]-target)**2).mean()-((p['empty'][i]-target)**2).mean()
                results[tag].append((i,pkg.lower().split('/')[0],bool(exact.any()),bool(exact[chosen].any()),float(delta)))
        print('scratch',sum(v.nbytes for v in w.workspace.values()))
    print('setup reference, bounded seconds',reference,setup)
    for tag,rec in results.items():
        print(tag,'any exact',sum(x[2] for x in rec),'retrieved exact',sum(x[3] for x in rec))
        for arm in [True,False]:
            g=defaultdict(list)
            for i,owner,hit,used,delta in rec:
                if hit==arm:g[owner].append(delta)
            if g:
                a=np.array([np.mean(x) for x in g.values()])
                ix=np.random.default_rng(815).integers(len(a),size=(10000,len(a)))
                print('exact',arm,'owners',len(a),'wide minus empty',a.mean(),np.quantile(a[ix].mean(1),[.025,.975]))
    (HERE/'coverage.json').write_text(json.dumps(results))
if __name__=='__main__':
    with threadpool_limits(limits=1):inspect()
