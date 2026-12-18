import random
from .dimension_search import fit,decode,execute
import time
from itertools import combinations
from . import procedure_memory as memory,procedures as p
from .paths import require


class Mixed:
    """Preserve each graph's real order when testing a rule against differently sized evidence."""
    def __init__(self,widths):
        self.parts=[]
        offset=0
        for n,k in widths:
            self.parts.append((p.Board(n,k),offset))
            offset+=k*n*n
        self.unit=sum(b.unit<<off for b,off in self.parts)
        self.full=(1<<offset)-1

    def pack(self,values):
        i=0
        result=0
        for b,offset in self.parts:
            result|=b.pack(values[i:i+b.count])<<offset
            i+=b.count
        require(i==len(values),"Lost measurement")
        return result

    def execute(self,program,x):
        result=0
        for b,offset in self.parts:
            value=b.execute(program,(x>>offset)&b.full)
            if value is None:return None
            result|=value<<offset
        return result


def experiments(seed):
    rng=random.Random(seed)
    n=11
    graphs=[]
    for j in range(48):
        p=rng.choice([.08,.12,.17,.24,.31,.4,.58,.76])
        edges={(a,b)for a in range(n)for b in range(n) if rng.random()<p}
        if j%7==0:edges={(a,b)for a,b in edges if a<b}
        if j%11==1:
            order=rng.sample(range(n),n)
            edges=set(zip(order,order[1:]))
        if j%5==2:edges={(a,b)for a,b in edges if a!=b}
        graphs.append(sum(1<<(i*n+j)for i,j in edges))
    return graphs


def acquire(pairs,seed,ask,mode):
    t=time.perf_counter_ns()
    first=search(7,pairs)
    code=first["program"]
    calls=first["tried"]
    pool=experiments(seed)
    options=[]
    if mode=="active":
        # Contrast predictions under competing explanations of partial evidence.
        for k in ("rank","compose","chain"):
            for cut in (8,24):
                rival=search(7,pairs[:cut],mode=k,limit=2200)
                c=rival["program"]
                calls+=rival["tried"]
                if c and c!=code and c not in options:options.append(c)
        proposals=[execute(c,11,pool)for c in [code,*options] if c]
        scores=[0]*len(pool)
        for a,b in combinations([v for v in proposals if v],2):
            for j,(u,v) in enumerate(zip(a,b)):scores[j]+=(u^v).bit_count()
        # Choose high-contrast graphs, preserving random coverage when all projections agree.
        order=sorted(range(len(pool)),key=lambda i:-scores[i])
    else:order=list(range(len(pool)))
    check=[]
    for i in order:
        x=pool[i]
        if x not in [v for v,_ in check]:check.append([x,ask(x)])
        if len(check)==6:break
    surprise=code and execute(code,11,[x for x,y in check])!=[y for x,y in check]
    if surprise or not code:
        update=search(7,pairs,extra=check,limit=24000)
        calls+=update["tried"]
        result=update["program"]
    else:result=code
    return dict(first=code,program=result,refuted=bool(surprise),questions=check,alternatives=len(options),
                tried=calls,elapsed=time.perf_counter_ns()-t)


def search(n,pairs,*,mode="compose",limit=12000,extra=None):
    """Expand intermediate programs, then try projections of two learned coordinates.
    A conflict under one coordinate triggers a search for a complementary one.
    """
    t=time.perf_counter_ns()
    model=memory.skills()
    lib=model["library"]
    chosen=list(range(len(lib)))
    if mode=="rank":
        gate=model["learned"]
        features=memory.descriptors(n,pairs,lib)
        chosen.sort(key=lambda i:-memory.value(gate["expression"],features[i]) if features[i] else 1e9)
    b=Mixed([(n,len(pairs)),(11,len(extra))]) if extra else p.Board(n,len(pairs))
    pairs=pairs+list(extra or [])
    x=b.pack([a for a,y in pairs])
    target=b.pack([y for a,y in pairs])
    base=[("t","x"),("not","x")]+[lib[i]for i in chosen]
    nodes={}
    layers=[]
    evaluations=0
    pairtests=0
    code=None
    def add(y,program):
        nonlocal evaluations,code
        evaluations+=1
        if y is not None and y not in nodes:
            nodes[y]=program
            layers[-1].append(y)
            if y==target:code=program
        if code or evaluations+pairtests>=limit:raise StopIteration
    def combine(left,right):
        nonlocal pairtests,code
        for u in left:
            for v in right:
                if u==v or (left is right and v<u):continue
                pairtests+=1
                learned=fit(b.full,target,u,v)
                if learned:
                    table,known=learned
                    code=("table",table,known,nodes[u],nodes[v])
                if code or evaluations+pairtests>=limit:raise StopIteration
    try:
        layers.append([])
        add(x,"x")
        add(b.unit,"i")
        for depth in range(1,5):
            layers.append([])
            for u in layers[depth-1]:
                for f in base:
                    add(b.execute(f,u),("call",nodes[u],f))
            if mode!="chain":
                for j in range(depth+1):
                    if j+depth<=3:combine(layers[j],layers[depth])
                if depth==3:combine(layers[2],layers[2])
    except StopIteration:pass
    if code:require(decode(b,code,x)==target,"Invalid learned program")
    return dict(program=code,tried=evaluations+pairtests,features=evaluations,distinct=len(nodes),
                pairtests=pairtests,elapsed=time.perf_counter_ns()-t)
