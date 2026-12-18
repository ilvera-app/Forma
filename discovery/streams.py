"""Independent resettable sources. A query reveals one scalar at the end of a word."""
import codecs,random
from collections import deque

KINDS=("counter","buffer","cascade","arbitrary","decoder","exception","compound")

def compile_graph(initial,step,observe):
    ids={initial:0}
    queue=deque([initial])
    edges=[]
    values=[]
    while queue:
        q=queue.popleft()
        values.append(observe(q))
        row=[]
        for a in range(4):
            t=step(q,a)
            if t not in ids:
                ids[t]=len(ids)
                queue.append(t)
            row.append(ids[t])
        edges.append(row)
        assert len(edges)<5000
    return dict(edges=edges,sensors=values)

def run(graph,w):
    i=0
    for a in w:i=graph["edges"][i][a]
    return graph["sensors"][i]

def source(kind,seed,j):
    base=random.Random(seed)
    rng=random.Random(seed*37+j)
    names=base.sample(range(4),4)
    if j>=4:names=base.sample(range(4),4)
    incident=[]
    if kind=="counter":
        n=rng.randrange(7,22)
        p=rng.randrange(2,n)
        def step(q,a):return ((q+1)%n,(q+p)%n,(2*q)%n,0)[names[a]]
        g=compile_graph(0,step,lambda q:int(q==n-1))
    elif kind=="buffer":
        n=3+(j%2)
        def step(q,a):
            x=names[a]
            if x<2:return (q+(x,))[-n:]
            if x==2:return q[1:]
            return q[::-1]if j%3 else ()
        g=compile_graph((),step,lambda q:q[0]+1 if q else 0)
    elif kind=="cascade":
        n=rng.randrange(3,6)
        k=rng.randrange(3,6)
        def step(q,a):
            x,y=q
            b=names[a]
            if b==0:return ((x+1)%n,(y+int(x==n-1))%k)
            if b==1:return (0,y)
            if b==2:return (x,(y+x)%k)
            return ((x+y)%n,y)
        g=compile_graph((0,0),step,lambda q:int(q[1]==k-1))
    elif kind=="arbitrary":
        n=rng.randrange(10,30)
        t=[[rng.randrange(n)for _ in names]for _ in range(n)]
        y=[rng.randrange(2)for _ in t]
        g=compile_graph(0,lambda q,a:t[q][a],lambda q:y[q])
    elif kind=="decoder":
        # State and output of the actual Python incremental UTF-8 decoder,
        # observed as the length emitted by the last byte, with replacement.
        data=[rng.randrange(65,91),rng.randrange(0x90,0xa0),rng.randrange(0xc2,0xe0),
              rng.choice([0xe1,0xe3,0xf0,0xf1])]
        def step(q,a):
            d=codecs.getincrementaldecoder("utf-8")("replace")
            d.setstate(q[0])
            return_value=d.decode(bytes([data[names[a]]]))
            return d.getstate(),len(return_value)
        g=compile_graph(((b"",0),0),step,lambda q:q[1])
    else:
        assert kind in ("exception","compound")
        # A rare seven-action suffix with one changing position.
        # The second block gets a new stem. Only the first member of each
        # block supplies one noisy trace ending at a fault.
        stem=base.choices(range(4),k=7)
        position=base.randrange(7)
        stem[position]=(j+seed)%4
        if kind=="compound":
            # Two examples in each block. Test novel combinations at both positions.
            other=base.choice([x for x in range(7)if x!=position])
            stem[other]=(seed+[0,1,3,2][j%4])%4
        pat=tuple(stem)
        def step(q,a):
            w=q+(a,)
            while w and w!=pat[:len(w)]:w=w[1:]
            return w
        g=compile_graph((),step,lambda q:int(q==pat))
        if j in (0,4)or (kind=="compound"and j in (1,5)):incident=[tuple(rng.choices(range(4),k=14))+pat]
    return g,incident

def compare(target,model):
    # Every future input word corresponds to a path in the reachable product.
    q=deque([(0,0,())])
    seen={(0,0)}
    while q:
        i,j,w=q.popleft()
        if target["sensors"][i]!=model["sensors"][j]:return w
        for a,(x,y)in enumerate(zip(target["edges"][i],model["edges"][j],strict=True)):
            if (x,y)not in seen:
                seen.add((x,y))
                q.append((x,y,w+(a,)))
    return None
