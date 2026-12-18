"""One serial session per arity. Run with python -B integrated.py for timing and checks."""
from build import build
from fast import *
from statistics import median
class Session:
    def __init__(self,d):
        self.world=Fast(d)
        self.Q=grids(d)[2]
        self.base=table(self.world.rules,self.Q)
        self.bank,self.fallback=build(self.world,self.Q)
    def predict(self,observe):
        w=self.world;b=self.bank
        def ask(i):
            bit=int(observe(tuple(map(int,w.X[i]))))
            if bit not in (0,1):raise ValueError('Expected a binary observation')
            return bit
        def retrieve(w,I,y):return b.attach(w,I,y,'','nearest')
        episode=w.episode(ask,retrieve=retrieve)
        z=np.unpackbits(b.f[b.last],axis=1)
        forecast=project(b.active,episode,self.Q,np.vstack([self.base,z,1-z]))[1]
        return forecast,episode,b.last.tolist()

def main():
    data=read(HERE/'test.json')
    start=time.perf_counter()
    sessions={d:Session(d) for d in range(2,6)}
    print('cold session setup including archive panel and transfer index',time.perf_counter()-start,flush=True)
    ref={d:World(d) for d in range(2,6)}
    logs=read(HERE/'test-compact.json');pred=np.load(HERE/'test-compact.npz')
    def trial(mode):
        out=[];start=time.perf_counter()
        for i,(_,_,_,d,e) in enumerate(data):
            s=sessions[d]
            def ask(x):return int(oracle(e,np.asarray([x]))[0])
            if mode=='wide-nearest':
                result,ep,idx=s.predict(ask)
            else:
                w=ref[d] if mode=='original' else s.world
                ep=w.episode(lambda j:ask(tuple(map(int,w.X[j]))),'loop')
                result=project(w,ep,s.Q,s.base)[1];idx=[]
            out.append((result,ep,idx))
        elapsed=time.perf_counter()-start
        tag='empty' if mode=='original' else mode
        for i,(r,ep,idx) in enumerate(out):
            assert [ep,idx]==logs[str(i)][tag]
            np.testing.assert_array_equal(r,pred[tag][i])
        return elapsed
    methods=['original','empty','wide-nearest']
    for name in methods:trial(name)
    times={name:[] for name in methods}
    for i in range(6):
        order=methods[i%3:]+methods[:i%3]
        for name in order:times[name].append(trial(name))
    for name,t in times.items():print(name,'median seconds',median(t),'ms/case',1000*median(t)/len(data),'times',t)
    print('integrated warm speedup vs unoptimized same starting library',median(times['original'])/median(times['wide-nearest']))
    for i in [26,9]:
        _,_,_,d,e=data[i]
        s=sessions[d];b=s.bank;Q=s.Q
        _,ep,idx=s.predict(lambda x:int(oracle(e,np.asarray([x]))[0]))
        y=oracle(e,Q)
        print('case',i,'losses',[(k,float(np.mean((pred[k][i]-y)**2))) for k in ('empty','wide-nearest')])
        print('first 3 selected expressions',[b.items[j] for j in idx[:3]],'proposal',ep['rule'],'accepted',ep['accept'])
if __name__=='__main__':
    with threadpool_limits(limits=1):main()
