"""Compile exactly when recent actions erase the influence of earlier history."""
import struct,itertools,time,random
from statistics import median
from .intuition import workload
from .concepts import Compiler
from .time_trial import *

def compose(m):
    # Fixed four-action baseline. Any start state is supported.
    compiler=Compiler(m)
    pack=struct.Struct("=I").unpack
    return {pack(bytes(w))[0]:compiler.block(w)for w in itertools.product(range(4),repeat=4)}

def induce(m,traces):
    # Intern equal transformations. Only paths encountered during training
    # are specialized. Each terminal is a proof over all model states.
    identity=tuple(range(len(m["edges"])))
    ids={identity:0}
    graph=[[None]*4]
    columns=[tuple(r[a]for r in m["edges"])for a in range(4)]
    for w in traces:
        node=0
        mapping=identity
        for a in reversed(w):
            mapping=tuple(mapping[j]for j in columns[a])
            if len(set(mapping))==1:
                graph[node][a]=-mapping[0]-1
                break
            if mapping not in ids:
                ids[mapping]=len(ids)
                graph.append([None]*4)
            dest=ids[mapping]
            graph[node][a]=dest
            node=dest
    # Every stored transition, including every early exit, must be correct.
    lookup=list(ids)
    for i,edges in enumerate(graph):
        for a,j in enumerate(edges):
            if j is None:continue
            correct=tuple(lookup[i][x]for x in columns[a])
            assert correct==(((-j-1,)*len(identity))if j<0 else lookup[j])
    return graph

def benchmark(m,seed):
    training,hold,noise=workload(m,seed)
    t=time.perf_counter_ns()
    jumps=compose(m)
    setup=time.perf_counter_ns()-t
    unpack=struct.Struct("=128I").unpack
    edges=m["edges"]
    def direct(w):
        s=0
        for a in w:s=edges[s][a]
        return s
    def fixed(w):
        s=0
        for k in unpack(w):s=jumps[k][s]
        return s
    # Same exact early exit principle, with all one-through-four action suffixes.
    t=time.perf_counter_ns()
    short=induce(m,[bytes(v)for v in itertools.product(range(4),repeat=4)])
    fixed_short=time.perf_counter_ns()-t
    t=time.perf_counter_ns()
    prior=induce(m,training)
    build=time.perf_counter_ns()-t
    def evaluate(graph,w):
        node=0
        for a in reversed(w):
            node=graph[node][a]
            if node is None:return fixed(w)
            if node<0:return -node-1
        return fixed(w)
    def four(w):return evaluate(short,w)
    def learned(w):return evaluate(prior,w)
    def time_fn(f,batch):
        t=time.perf_counter_ns()
        vals=list(map(f,batch))
        return time.perf_counter_ns()-t,vals
    t=time.perf_counter_ns()
    methods=[fixed,four,learned]
    # Route a whole model using training timings, with no timing on test for selection.
    best=min(methods,key=lambda f:median(time_fn(f,training)[0]for _ in range(3)))
    calibration=time.perf_counter_ns()-t
    r=dict(fixed_setup=setup,extra_setup=build+fixed_short+calibration,states=len(prior),choice=best.__name__)
    for name,batch in (("plans",hold),("noise",noise)):
        expected=list(map(direct,batch))
        assert not set(batch)&set(training)
        times=defaultdict(list)
        for rep in range(7):
            fns=[direct,fixed,four,learned]
            random.Random(rep+seed).shuffle(fns)
            for f in fns:
                dt,values=time_fn(f,batch)
                assert values==expected
                times[f.__name__].append(dt)
        median_ns={k:median(v)for k,v in times.items()}
        median_ns["chosen"]=median_ns[best.__name__]
        # Count independent conclusions before a fallback.
        stops=0
        for w in batch:
            node=0
            for a in reversed(w):
                node=prior[node][a]
                if node is None:break
                if node<0:
                    stops+=1
                    break
        r[name]=dict(ns=median_ns,stops=stops,n=len(batch))
    return r

def main():
    files=read(DEST/"lock.json")
    results=[]
    for kind in KINDS:
        for i in range(6):
            name=f"{kind}/{i:02}.bin"
            require(sha(BANK/name)==files[name],"changed model")
            r=next(r for r in load(kind,i)["records"]if r["arm"]=="learned"and r["j"]==0)
            results.append(dict(kind=kind,i=i,**benchmark(r["versions"][-1][1],28815+i)))
    totals={}
    for mode in ["plans","noise"]:
        t=Counter()
        for r in results:
            t.update(r[mode]["ns"])
            t.update(stops=r[mode]["stops"],n=r[mode]["n"])
        totals[mode]=t
    totals["choices"]=Counter(r["choice"]for r in results)
    for k in ["fixed_setup","extra_setup","states"]:totals[k]=sum(r[k]for r in results)
    print(totals)
    f=DEST/"reverse-speed.json"
    if not f.exists():seal(f,dict(results=results,totals=totals,source=sha(__file__)))
if __name__=="__main__":main()
