"""Find small joint explanations in the consequences of earlier attempts.

Directions encode proportional variation on the supplied inputs. Matching
directions in a quotient finds sparse spans without enumerating all tuples.
A matching span is neither evidence for intended extrapolation nor an action.
"""
from __future__ import annotations

from collections import Counter,defaultdict
from dataclasses import dataclass
import itertools,math,time

from .concepts import INT,Outside,Term,arg,execute,literal,same,simplify
from .motion import fit
from .paths import canonical,key,require


def centered(v):
    return tuple(x-v[0]for x in v[1:])


def direction(v):
    """Primitive representative. Nonzero scalar multiples have one identity."""
    d=math.gcd(*v)
    if not d:return ()
    if next(x for x in v if x)<0:d=-d
    return tuple(x//d for x in v)


def remove(v,along):
    """Eliminate one coordinate over the rationals using only integer products."""
    pivot=next(i for i,x in enumerate(along)if x)
    a,b=along[pivot],v[pivot]
    return direction([a*x-b*y for x,y in zip(v,along,strict=True)])


def spans(columns,y,*,width=3,starts=None,meter=None,stop=None):
    """Yield minimal independent supports. Input vectors must have equal lengths."""
    stats=meter if meter is not None else Counter()
    end=stop or (lambda:False)
    aim=direction(centered(y))
    if not aim or not columns:return
    q={}
    for i,column in enumerate(columns):
        if end():return
        v=direction(centered(column))
        if not v:continue
        if v==aim:
            yield (i,)
            continue
        if width>1:
            q[i]=remove(v,aim)
            stats["projections"]+=1
    if width<=1:return
    finished=set()
    def collisions(axes):
        seen=defaultdict(list)
        for k,r in axes.items():
            for j in seen[r]:
                stats["collisions"]+=1
                yield j,k
            seen[r].append(k)
    for i,j in collisions(q):
        if end():return
        yield i,j
    if width<=2:return
    for i in list(q)[:starts]:
        if end():return
        reduced={}
        stats["axes"]+=1
        for j,r in q.items():
            if j in finished or q[i]==r:continue
            reduced[j]=remove(r,q[i])
            stats["projections"]+=1
        for j,k in collisions(reduced):
            if end():return
            # A dependent pair has already been offered at lower dimension.
            if q[j]==q[k]:continue
            yield tuple(sorted((i,j,k)))
        finished.add(i)


def reference(columns,y):
    # The same exact fit tests a newly identified state and a proposed feature basis.
    m=fit([[x[i]for x in columns]+[1] for i in range(len(y))],[[v]for v in y])
    if not m or any(k.denominator!=1 for k, in m):return None
    scale=tuple(int(k)for k, in m)
    if not all(scale[:-1])or max(abs(c).bit_length()for c in scale)>16:return None
    return scale


def contrast(columns,y):
    # At most three independent directions. Eliminate a pivot without a floating
    # estimate or a rational object per cell. Residual checking occurs below.
    v=columns[0]
    idx=next((i for i,x in enumerate(v)if x),None)
    if idx is None:return
    g=v[idx]
    if len(columns)==1:
        if y[idx]%g:return
        return (y[idx]//g,)
    def reduce(c):
        k=c[idx]
        return tuple(g*a-k*b for a,b in zip(c,v,strict=True))
    rest=contrast([reduce(t)for t in columns[1:]],reduce(y))
    if not rest:return
    pre=y[idx]-sum(t[idx]*r for t,r in zip(columns[1:],rest,strict=True))
    if pre%g:return
    return (pre//g,*rest)


def solve(columns,y):
    require(1<=len(columns)<=3 and all(len(c)==len(y)and c for c in columns),"Different observations")
    weights=contrast([centered(v)for v in columns],centered(y))
    if not weights or not all(weights):return None
    bias=y[0]-sum(v[0]*b for v,b in zip(columns,weights,strict=True))
    if max(abs(z).bit_length()for z in [bias,*weights])>16:return None
    for j,wanted in enumerate(y):
        if bias+sum(v[j]*b for v,b in zip(columns,weights,strict=True))!=wanted:return None
    return (*weights,bias)


def collect(sit,extra,cap,deadline):
    """Cover observables of raw roles using a charged slice of the existing budget."""
    from .concepts import OPS,shape
    before=set(sit.records)
    before.update(t.identity for t,_ in extra)
    types=[shape(col)for col in sit.columns]
    leaves=[arg(i)for i in range(len(types))]
    operations=[]
    for name,spec in OPS.items():
        n=spec.arity
        if n>2:continue
        for indices in itertools.product(range(len(types)),repeat=n):
            if spec.symmetric and indices[1]<indices[0]:continue
            base=tuple(types[i]for i in indices)
            if not spec.accepts(base):continue
            if spec.output(base)not in (None,INT)and name!="item":continue
            t=Term(name,tuple(leaves[i]for i in indices))
            if t.identity not in before:operations.append(t)
    operations.sort(key=lambda t:(t.size,t.identity))
    good=0;charged=0
    for t in operations[:cap]:
        if deadline is not None and time.monotonic()>=deadline:break
        charged+=1
        obs=sit.observe(t)
        if obs and obs.type==INT:good+=1
    return dict(used=charged,offered=len(operations),valid=good)


def emit(terms,scales):
    """Use normal typed terms, so every existing reader and checker sees the computation."""
    value=None
    entries=[*zip(scales[:-1],terms,strict=True)]
    entries.sort(key=lambda t:(t[0]<0,t[1].size,t[1].identity))
    for n,item in entries:
        factor=item if abs(n)==1 else Term("product",(item,literal(abs(n))))
        if value is None:
            value=factor if n>0 else Term("negate",(factor,))
        else:value=Term("difference"if n<0 else"combine",(value,factor))
    if scales[-1]:
        value=Term("difference"if scales[-1]<0 else"combine",(value,literal(abs(scales[-1]))))
    return simplify(value)


def available(sit):
    if sit.output_kind!=INT or len(set(sit.target))<3 or len(sit.rows)<5:return 0
    return max(0,min(3,(len({canonical(row)for row in sit.rows})-3)//2))


@dataclass(frozen=True)
class Column:
    term:Term
    values:tuple
    cost:int


def candidates(sit,extra=(),maximum=192):
    paths={}
    rows=((p.t,p.values)for p in sit.records.values() if p)
    for t,out in itertools.chain(rows,extra):
        if not t.uses or t.size>18 or t.depth>9:continue
        if not t.uses.issubset(range(sit.input_n))or len(out)!=len(sit.rows):continue
        if not all(type(v)is int for v in out)or len(set(out))<2:continue
        weight=2*t.size+sum(abs(x.atom).bit_length()if type(x.atom)is int else 5
                              for x in t.parts()if x.name=="literal")
        # Prefer shorter agents of the same variation. This may lose useful scales.
        sig=direction(centered(out))
        if sig not in paths or (weight,t.identity)<(paths[sig].cost,paths[sig].term.identity):
            paths[sig]=Column(t,tuple(out),weight)
    return sorted(paths.values(),key=lambda x:(x.cost,x.term.identity))[:maximum]


def forward(values,target,maximum):
    """Orthogonal matching pursuit control using the same measurements and no labels beyond them."""
    import numpy as np
    if not values:return
    x=np.asarray(values,dtype="d").T
    y=np.asarray(target,dtype="d")
    x-=x.mean(axis=0)
    y-=y.mean()
    norms=np.maximum(np.linalg.norm(x,axis=0),1e-14)
    x/=norms
    residual=y.copy()
    chosen=[]
    for _ in range(maximum):
        score=abs(x.T@residual)
        if chosen:score[chosen]=-1
        j=int(np.argmax(score))
        if score[j]<0:break
        chosen.append(j)
        yield tuple(chosen)
        active=x[:,chosen]
        estimate=np.linalg.lstsq(active,y,rcond=None)[0]
        residual=y-active@estimate


def propose(sit,extra=(),*,allowance=4,mode="full",deadline=None):
    """Pay for complete expression tests and record the cost of the algebra separately."""
    depth=available(sit)
    stats=Counter()
    records=[]
    started=time.perf_counter()
    expired=lambda:deadline is not None and time.monotonic()>=deadline
    if not depth or allowance<=0 or expired():return [],dict(used=0,projections=0,offered=0,receipts=[])
    pool=candidates(sit,extra)
    if mode=="inputs":pool=[q for q in pool if q.term.name=="input"]
    require(mode in ("full","inputs","forward"),"Unknown comparison")
    values=[v.values for v in pool]
    answers={}
    if mode=="forward":
        choices=forward(values,sit.target,depth)
    else:
        choices=spans(values,sit.target,width=depth,starts=18,meter=stats,stop=expired)
    order=None
    for indices in choices:
        if order is not None and len(indices)>order:break
        if expired()or stats["fitted"]>=768:break
        stats["fitted"]+=1
        try:
            factors=solve([values[i]for i in indices],sit.target)
            if not factors:continue
            terms=[pool[i].term for i in indices]
            expression=emit(terms,factors)
            if (expression.size>52 or expression.depth>16 or not expression.uses
                    or expression.identity in sit.records):continue
            # Reparse and check identity before the independent execution.
            require(Term.read(expression.code).identity==expression.identity,"Unrepresentable quantity")
        except Outside:
            stats["unsupported"]+=1;continue
        complexity=sum(pool[i].cost for i in indices)+sum(2*abs(v).bit_length()for v in factors)
        order=len(indices)
        answers.setdefault(expression.identity,(complexity,expression,indices,factors))
    found=[]
    rank=sorted(answers.values(),key=lambda z:(z[0],z[1].size,z[1].identity))
    charged=0
    for cost,t,idx,coeff in rank[:allowance]:
        if expired():break
        charged+=1
        require(reference([values[j] for j in idx],sit.target)==coeff,"Different independent solution")
        result=sit.observe(t)
        if result is None or not result.matches:continue
        result.route="joint numerical explanation"
        result.probability=.5
        found.append(result)
        records.append(dict(hypothesis=t.identity,source=sit.source,
                    features=[pool[i].term.identity for i in idx],effects=[key(values[i])for i in idx],
                    coefficients=list(coeff[:-1]),offset=coeff[-1],parameters=len(coeff),
                    samples=len(sit.rows),score=cost,verified_here=False,authority=None))
    return found,dict(mode=mode,offered=len(answers),used=charged,distinct=len(pool),matched=len(found),
             projections=stats["projections"],axes=stats["axes"],fitted=stats["fitted"],
             collisions=stats["collisions"],invalid=stats["unsupported"],receipts=records,expired=expired(),
             time_ms=round((time.perf_counter()-started)*1000,4))
