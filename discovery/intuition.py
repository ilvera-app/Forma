"""Learn nested action programs from prior plans and compile each to a state transformation."""
from .concepts import Compiler
from collections import Counter,deque
from statistics import median
import random,time,itertools,struct

def transitions(m):
    return [tuple(row[a]for row in m["edges"])for a in range(4)]

def induce(m,traces,limit=48):
    # Each new instruction is the composition of two old instructions, including
    # previously invented ones. Use savings on training sequences as selection signal.
    ops=transitions(m)
    grammar=[]
    depth=[0]*4
    words=[bytes([a])for a in range(4)]
    for _ in range(limit):
        counts=Counter()
        for w in traces:counts.update(zip(w,w[1:]))
        if not counts:break
        (a,b),support=counts.most_common(1)[0]
        if support<max(4,len(traces)//2):break
        raw=bytes([a,b])
        token=bytes([len(ops)])
        revised=[w.replace(raw,token)for w in traces]
        if sum(map(len,traces))-sum(map(len,revised))<=len(traces)//2:break
        grammar.append((raw,token))
        words.append(words[a]+words[b])
        ops.append(tuple(ops[b][s]for s in ops[a]))
        depth.append(1+max(depth[a],depth[b]))
        traces=revised
    # Audit every primitive from every start state using independent balanced composition.
    verifier=Compiler(m)
    for w,t in zip(words,ops):
        assert verifier.block(tuple(w))==t
    return grammar,ops,depth,words

def shortest(m):
    # For every possible start state find one shortest plan to each next observation.
    paths=[]
    for i in range(len(m["edges"])):
        found={}
        visited={i}
        q=deque([(i,b"")])
        while q:
            s,w=q.popleft()
            for a,j in enumerate(m["edges"][s]):
                u=w+bytes([a])
                found.setdefault(m["sensors"][j],(u,j))
                if j not in visited:q.append((j,u));visited.add(j)
        paths.append(list(found.values()))
    return paths

def workload(m,seed):
    rng=random.Random(seed)
    p=shortest(m)
    def planned():
        i=rng.randrange(len(p))
        w=bytearray()
        while len(w)<512:
            u,i=rng.choice(p[i])
            w.extend(u)
        return bytes(w[:512])
    training=[planned()for _ in range(64)]
    hold=[planned()for _ in range(384)]
    noise=[bytes(rng.choices(range(4),k=512))for _ in hold]
    return training,hold,noise

def bench(m,seed):
    training,hold,noise=workload(m,seed)
    t=time.perf_counter_ns()
    grammar,ops,depth,words=induce(m,training)
    build=time.perf_counter_ns()-t
    edges=m["edges"]
    out=m["sensors"]
    def direct(w):
        s=0
        for a in w:s=edges[s][a]
        return s
    def encoded(w):
        for raw,token in grammar:w=w.replace(raw,token)
        return w
    def learned(w):
        s=0
        for a in encoded(w):s=ops[a][s]
        return s
    # A strong fixed baseline, using native unpack to read four actions at a time.
    t=time.perf_counter_ns()
    pack=struct.Struct("=128I").unpack
    index=struct.Struct("=I").unpack
    compiler=Compiler(m)
    jumps={index(bytes(w))[0]:compiler.block(w)for w in itertools.product(range(4),repeat=4)}
    fixed_build=time.perf_counter_ns()-t
    def fixed(w):
        s=0
        for k in pack(w):s=jumps[k][s]
        return s
    def speed(fn,batch):
        t=time.perf_counter_ns()
        v=list(map(fn,batch))
        return time.perf_counter_ns()-t,v
    # Select a prefix on training traces only. Include this cost in setup.
    start_calibration=time.perf_counter_ns()
    saved=grammar
    scored=[]
    for n in sorted(set(min(len(saved),v)for v in [2,4,8,16,32,48])):
        grammar=saved[:n]
        scored.append((median(speed(learned,training)[0]for _ in range(3)),n))
    _,n=min(scored)
    grammar=saved[:n]
    d=dict(invented=n,depth=max(depth[:n+4]),longest=max(map(len,words[:n+4])),build=build+time.perf_counter_ns()-start_calibration,fixed_build=fixed_build)
    for name,batch in (("plans",hold),("noise",noise)):
        times={k:[]for k in ["direct","learned","fixed"]}
        expected=list(map(direct,batch))
        for _ in range(5):
            fns=[direct,learned,fixed]
            random.Random(seed+_).shuffle(fns)
            for fn in fns:
                dt,v=speed(fn,batch)
                assert v==expected
                times[fn.__name__].append(dt)
        d[name]=dict(raw=sum(map(len,batch)),compressed=sum(len(encoded(w))for w in batch),
           unique=len(set(batch)-set(training)),ns={k:median(v)for k,v in times.items()})
    return d
