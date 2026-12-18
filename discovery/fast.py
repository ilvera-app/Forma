"""Compile recent history until a provable endpoint is known. Bound growth and fall back exactly."""
from .reverse_compile import compose
from .intuition import workload
from .time_trial import read,DEST,KINDS,require,sha,BANK,load,Counter,seal,defaultdict
from statistics import median
import struct,time,itertools,random

def reverse(m,traces=(),limit=256,depth=3):
    identity=tuple(range(len(m["edges"])))
    ids={identity:0}
    graph=[[None]*4]
    columns=[tuple(r[a]for r in m["edges"])for a in range(4)]
    def extend(i,a):
        current=graph[i][a]
        if current is not None:return current
        transform=maps[i]
        v=tuple(transform[x]for x in columns[a])
        if v.count(v[0])==len(v):dest=-v[0]-1
        elif v in ids:dest=ids[v]
        elif len(graph)<limit:
            dest=len(graph)
            graph.append([None]*4)
            maps.append(v)
            ids[v]=dest
        else:return None
        graph[i][a]=dest
        return dest
    maps=[identity]
    start=0
    for _ in range(depth):
        stop=len(graph)
        for i in range(start,stop):
            for a in range(4):extend(i,a)
        start=stop
    for w in traces:
        i=0
        for a in reversed(w[-24:]):
            i=extend(i,a)
            if i is None or i<0:break
    return graph

class Fast:
    def __init__(self,m,traces,depth=3):
        self.table=reverse(m,traces,depth=depth)
        self.edges=m["edges"]
    def state(self,w):
        node=0
        for a in reversed(w):
            node=self.table[node][a]
            if node is None:break
            if node<0:return -node-1
        i=0
        for a in w:i=self.edges[i][a]
        return i

def bench(m,seed):
    train,plans,noise=workload(m,seed)
    t=time.perf_counter_ns()
    jumps=compose(m)
    pack=struct.Struct("=128I").unpack
    fixed_setup=time.perf_counter_ns()-t
    def fixed(w):
        s=0
        for k in pack(w):s=jumps[k][s]
        return s
    def direct(w):
        s=0
        for a in w:s=edges[s][a]
        return s
    edges=m["edges"]
    t=time.perf_counter_ns()
    table=Fast(m,train)
    learned_setup=time.perf_counter_ns()-t
    t=time.perf_counter_ns()
    short=Fast(m,[],depth=4)
    short_setup=time.perf_counter_ns()-t
    def evaluate(graph,w):
        node=0
        for a in reversed(w):
            node=graph[node][a]
            if node is None:break
            if node<0:return -node-1
        return fixed(w)
    def adaptive(w):return evaluate(table.table,w)
    def four(w):return evaluate(short.table,w)
    def bounded(w):return table.state(w)
    r=dict(fixed_setup=fixed_setup,learned_setup=learned_setup,short_setup=short_setup,states=len(table.table))
    for key_,batch in (("plans",plans),("noise",noise)):
        expected=list(map(direct,batch))
        times=defaultdict(list)
        for j in range(5):
            fns=[direct,fixed,four,adaptive,bounded]
            random.Random(j+seed).shuffle(fns)
            for fn in fns:
                t=time.perf_counter_ns()
                check=list(map(fn,batch))
                times[fn.__name__].append(time.perf_counter_ns()-t)
                require(check==expected,"incorrect state")
        r[key_]={k:median(v)for k,v in times.items()}
        r[key_]["fresh"]=len(set(batch)-set(train))
        r[key_]["n"]=len(batch)
    return r

def benchmark():
    files=read(DEST/"lock.json")
    results=[]
    for kind in KINDS:
        for i in range(6,12):
            name=f"{kind}/{i:02}.bin"
            require(sha(BANK/name)==files[name],"changed model")
            r=next(r for r in load(kind,i)["records"]if r["arm"]=="learned"and r["j"]==0)
            results.append(dict(kind=kind,i=i,**bench(r["versions"][-1][1],18815+i)))
    totals={}
    for mode in ["plans","noise"]:
        t=Counter()
        for r in results:t.update(r[mode])
        totals[mode]=t
    for k in ["fixed_setup","short_setup","learned_setup","states"]:totals[k]=sum(r[k]for r in results)
    print(totals)
    f=DEST/"bounded-speed.json"
    if not f.exists():seal(f,dict(results=results,totals=totals,source=sha(__file__)))
if __name__=="__main__":benchmark()
