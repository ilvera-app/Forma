"""Compare identical graph semantics. CPU times exclude verification; setup is separate."""
from checks import src,edit
from core import *
import gc,psutil,time,tracemalloc,statistics,random,hashlib
from pathlib import Path
D=Path(__file__).parent
def case(name):
    if name=='deep':
        return [src()]+[Node('all',(k-1,)) for k in range(1,100000)],{0:True},[[(0,bool(i%2))] for i in range(3)]
    if name=='fanout':
        return [src()]+[Node('all',(0,))]*99999,{0:True},[[(0,bool(i%2))] for i in range(3)]
    # 100 partitions. A changed input reaches 400 selectors, of which
    # one in ten reads that input. Two further layers consume their outputs.
    init={i:(i%4!=3) for i in range(400)}
    ns=[src() for _ in init]
    for g in range(100):
        a,b,c,d=range(4*g,4*g+4)
        head=len(ns)
        for j in range(400):ns.append(Node('select',(a if j%10 else d,b,c)))
        for j in range(400):ns.append(Node('any',(head+j,b)))
        for j in range(196):ns.append(Node('all',(head+400+j,head+600+j)))
    assert len(ns)==100000
    rng=random.Random(2221)
    if name=='local':
        change=[[(4*g+2,False)] for g in rng.sample(range(100),40)]
    elif name=='switch':
        change=[[(4*g,False),(4*g+3,True)] for g in rng.sample(range(100),12)]
    elif name=='dense':
        change=[[(4*g+k,bool(i%2)) for g in range(100) for k in (1,2)] for i in range(5)]
    return ns,init,change
def run():
    output={}
    for name in ['local','switch','dense','deep','fanout']:
        graph,x,changes=case(name)
        output[name]={};expected=[]
        for mode in World.strategies:
            gc.collect();start=time.perf_counter()
            w=World(graph,x,mode)
            build=time.perf_counter()-start
            ticks=[];work=[]
            for j,delta in enumerate(changes):
                t=time.perf_counter_ns();edit(w,delta)
                ticks.append((time.perf_counter_ns()-t)/1e6);work.append(w.work)
                sig=hashlib.sha256(bytes(w.values)+repr(w.reads).encode()+bytes(w.stamps)).hexdigest()
                if mode=='full':expected.append(sig)
                else:assert sig==expected[j],(mode,name,j)
            del w
            rec=dict(build_s=round(build,4),median_ms=round(statistics.median(ticks),5),
                     p95_ms=round(sorted(ticks)[math.ceil(.95*len(ticks))-1],5),
                     median_nodes=statistics.median(work),samples_ms=ticks)
            output[name][mode]=rec
            print(name,mode,{k:v for k,v in rec.items() if k!='samples_ms'},flush=True)
        del graph,x
    graph,x,changes=case('local')
    for mode in World.strategies:
        gc.collect();tracemalloc.start()
        w=World(graph,x,mode);edit(w,changes[0])
        current,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
        output['local'][mode]['peak_MiB']=peak/2**20
        print(mode,'peak allocation MiB',round(peak/2**20,2),flush=True)
        del w
    local=output['local']
    ratio=local['active']['median_ms']/local['static']['median_ms']
    print('local reduction',round(1-ratio,5),'20% gate',ratio<=.8)
    (D/'stress.json').write_text(json.dumps(output,indent=2))
if __name__=='__main__':
    psutil.Process().nice(psutil.IDLE_PRIORITY_CLASS)
    assert __debug__;run()
