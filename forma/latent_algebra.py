"""Discover hidden factors of a measured rule by merging states under every continuation."""
from itertools import combinations,product
from functools import lru_cache
from .growing_language import canonical_machine,commutes,fit,state,seeds,refine
from .paths import key,require


def words(depth):
    for n in range(depth+1):
        for a in range(n+1):
            for b in range(n-a+1):
                for c in range(n-a-b+1):yield a,b,c,n-a-b-c


def add(x,y):return tuple(a+b for a,b in zip(x,y))


def induce(evidence,cap=32):
    """Expand observation depth only when a compressed hypothesis is contradicted."""
    for depth in range(9):
        tests=list(words(depth))
        def signature(x):return bytes(evidence[add(x,t)] for t in tests)
        try:
            access=[(0,)*4]
            index={signature(access[0]):0}
            table=[]
            for x in access:
                row=[]
                for j in range(4):
                    y=tuple(a+int(i==j) for i,a in enumerate(x))
                    sig=signature(y)
                    if sig not in index:
                        index[sig]=len(access)
                        access.append(y)
                    row.append(index[sig])
                if len(access)>cap:break
                table.append(tuple(row))
            if len(access)>cap:continue
            table=tuple(table)
            if not commutes(tuple(zip(*table))):continue
            output=fit(table,evidence)
            if output is not None:return table,output,depth
        except KeyError:return None
    return None


def collapse(table,a,b):
    # A hypothetical equality must be preserved under all four next observations.
    parent=list(range(len(table)))
    def root(q):
        while parent[q]!=q:q=parent[q]
        return q
    pairs=[(a,b)]
    for x,y in pairs:
        u,v=root(x),root(y)
        if u!=v:
            parent[v]=u
            pairs.extend(zip(table[u],table[v]))
    reps=list(dict.fromkeys(root(q) for q in range(len(table))))
    proj=tuple(reps.index(root(q)) for q in range(len(table)))
    child=tuple(tuple(proj[x] for x in table[q]) for q in reps)
    return child,proj


def factors(table,library,links):
    if table in library:return
    library.add(table)
    children={}
    for i,j in combinations(range(len(table)),2):
        t,p=collapse(table,i,j)
        if len(t)>1:children.setdefault(t,p)
    for t,p in children.items():
        require(p[0]==0 and all(p[table[q][j]]==t[p[q]][j] for q in range(len(table)) for j in range(4)),
                "Broken quotient")
        links.append((key(table),key(t),p))
        factors(t,library,links)


@lru_cache(maxsize=40000)
def fuse(a,b,cap=18):
    pairs=[(0,0)]
    index={pairs[0]:0}
    out=[]
    for i,j in pairs:
        row=[]
        for z in zip(a[i],b[j]):
            if z not in index:
                if len(pairs)>=cap:return None
                index[z]=len(pairs)
                pairs.append(z)
            row.append(index[z])
        out.append(tuple(row))
    t=tuple(out)
    if len(t)<=max(len(a),len(b)):return None
    return t,tuple(i for i,j in pairs),tuple(j for i,j in pairs)


def catalogue(library,rounds=2,cap=32):
    # Only use a small factor in each extension. Never enumerate target readouts.
    bank={t:() for t in sorted(library,key=lambda t:(len(t),t))}
    units=[a for a in bank if len(a)<=5]
    frontier=list(bank)
    for _ in range(rounds):
        extra={}
        for a in units:
            for b in frontier:
                pair=fuse(a,b,cap)
                if pair:
                    t,u,v=pair
                    if t not in bank and t not in extra:extra[t]=(a,b,u,v)
        bank.update(extra)
        frontier=list(extra)
    return bank


def blind():
    """A strong scratch baseline. Search unlabeled transition systems from raw symbols."""
    seeds0=set(t for n in (1,2,3) for t in seeds(n))
    return seeds0


def trajectory(cap=18):
    # Independent high-capacity, single changing map with arbitrary tail and cycle.
    lib=set()
    for n in range(2,cap+1):
        for end in range(n):
            for flags in product(range(2),repeat=4):
                if any(flags):
                    lib.add(tuple(tuple((q+1 if q<n-1 else end) if b else q for b in flags)for q in range(n)))
    return lib


def explain(bank,table):
    if not bank[table]:return dict(id=key(table),base=True)
    a,b,u,v=bank[table]
    return dict(id=key(table),left=explain(bank,a),right=explain(bank,b),projections=[u,v])


def solve(bank,evidence):
    # MDL proxy. Minimize reachable states, prefer reuse, stable ties independent of labels.
    for i,t in enumerate(sorted(bank,key=lambda t:(len(t),bool(bank[t]),t)),1):
        output=fit(t,evidence)
        if output is not None:
            return dict(code=dict(delta=t,output=output),proof=explain(bank,t),tested=i)
    return dict(code=None,tested=len(bank))
