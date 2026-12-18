"""One typed program search. Only the observed values and classroom memory enter."""
import itertools,math
from collections import Counter,defaultdict
from functools import lru_cache
from . import concepts as c,imagine,python_edge as edge
from .paths import require,canonical
T=c.Term
A=c.arg
L=c.literal
BOUND=4000
FAULT=(ValueError,TypeError,ArithmeticError,IndexError,KeyError,AttributeError)
UNARY=[k for k,v in c.OPS.items()if v.arity==1]
BINARY=[k for k,v in c.OPS.items()if v.arity==2]
BINDS={"keep_each","map_each","accumulate","from_first"}
KERNELS=tuple(c.OPS)+tuple(c.EXTENDED)+("from_first","accumulate")
CONSTANTS=tuple(map(L,imagine.ATOMS))

def atom(x):
    if type(x)is list:return (list,tuple((type(v),v)for v in x))
    return (type(x),x)

@lru_cache(maxsize=32)
def single(kind):
    ops=[k for k in UNARY if c.OPS[k].accepts((kind,))]
    if kind==c.INT:ops.append("indexes")
    if kind in (c.ITEMS,c.TEXT):ops.append("unique")
    if kind in (c.REAL,c.TEXT,c.BOOL):ops.append("integer")
    return tuple(ops)

@lru_cache(maxsize=64)
def double(a,b):
    ops=[k for k in BINARY if c.OPS[k].accepts((a,b))]
    if a==b==c.INT:ops+=["xor","intersect_bits","union_bits","power"]
    if a==c.REAL and b==c.INT:ops.append("power")
    return tuple(ops)

def primitive(name,values):
    try:return c.apply(name,values)
    except FAULT:return None

def eval_term(t,x):
    try:return t.solve(x)
    except FAULT:return None

def print_program(t,n):
    return edge.definition("compute",tuple("x"+str(i)for i in range(n)),t)

def order(t):
    return (t.size,-len(t.uses),t.depth,repr(t.code))

def valid_terms(terms,n):
    for t in sorted(terms,key=order):
        try:print_program(t,n)
        except FAULT:continue
        yield t

class State:
    __slots__=("t","col","kind","mask","distance","fresh")
    def __init__(self,t,col,kind,mask,dist,fresh):
        self.t=t;self.col=col;self.kind=kind;self.mask=mask
        self.distance=dist;self.fresh=fresh

def paths(pool,split):
    """Bound roles determine legality. All effects use this same transition relation."""
    for p in pool[split:]:
        if not p.t.uses:continue
        for op in single(p.kind):yield op,(p,)
    for i,p in enumerate(pool):
        for j in range(split if i<split else 0,len(pool)):
            q=pool[j]
            if not (p.t.uses or q.t.uses):continue
            if p.t.size+q.t.size>13:continue
            for op in double(p.kind,q.kind):
                if i>j and op in c.OPS and c.OPS[op].symmetric:continue
                if i==j and op not in ("product","combine","append","power"):continue
                yield op,(p,q)

def lift(inputs,rows):
    """Bind the same scalar operations to an arbitrary element or running state."""
    for s in inputs:
        if s.kind not in (c.ITEMS,c.TEXT):continue
        elements=[x for col in s.col for x in col]
        if not elements or len(elements)>384:continue
        kind=c.shape(elements)
        if not kind:continue
        item=A(14);state=A(15)
        local=[T(k,(item,))for k in single(kind)]
        peers=[(v,c.kind(v.atom))for v in CONSTANTS]+[(v.t,v.kind)for v in inputs if v is not s]
        for peer,pk in peers:
            for op in double(kind,pk):
                local.append(T(op,(item,peer)))
                if not (op in c.OPS and c.OPS[op].symmetric)and op in double(pk,kind):
                    local.append(T(op,(peer,item)))
        for term in local:
            yield T("map_each",(s.t,term))
            if term.name in c.OPS and c.OPS[term.name].returns==c.BOOL:
                yield T("keep_each",(s.t,term))
        if kind==c.INT and s.kind==c.ITEMS:
            for op in double(kind,kind):
                if op in c.OPS and c.OPS[op].returns in (c.BOOL,c.REAL):continue
                step=T(op,(state,item))
                for seed in CONSTANTS:
                    if type(seed.atom)is int:yield T("accumulate",(s.t,seed,step))
                yield T("from_first",(s.t,item,step))

def beam(nodes,width,prior):
    # Keep useful effects but reserve capacity for diverse types and variable bindings.
    def score(p):
        return p.distance+.22*prior.get(p.t.name,0)+.07*len(p.t.uses)-.047*p.t.size
    ranked=sorted(nodes,key=score,reverse=True)
    used=Counter();chosen=[];later=[]
    for p in ranked:
        token=(p.kind,p.t.name)
        if used[token]>=2:later.append(p);continue
        chosen.append(p);used[token]+=1
        if len(chosen)>=width:return chosen
    return (chosen+later)[:width]

class Search:
    def __init__(self,rows,limit):
        self.inputs=[x for x,y in rows];self.goal=tuple(y for x,y in rows)
        self.n=len(rows);self.d=len(self.inputs[0]);self.full=(1<<self.n)-1
        self.pool=[];self.seen=set();self.solutions={};self.tried=set();self.cost=0
        self.limit=limit;self.guards=defaultdict(list);self.branches=defaultdict(list)
        self.traces={};self.reused=set();self.partial=0
        self.target=tuple(map(atom,self.goal))
    def admit(self,t,col,origin=None):
        if all(x is None for x in col):return
        sig=tuple(map(atom,col))
        mask=sum(1<<j for j,(x,y)in enumerate(zip(sig,self.target))if x==y)
        if mask==self.full and t.uses:
            self.solutions[t]=True
            if origin is not None:self.reused.add(t)
        if sig in self.seen:return
        self.seen.add(sig)
        if mask and mask!=self.full:
            self.branches[mask].append(t)
        if None in col:
            self.partial+=1
            return
        kind=c.shape(col)
        if kind is None:return
        if kind==c.BOOL:
            m=sum(1<<j for j,x in enumerate(col)if x)
            if 0<m<self.full:self.guards[m].append(t)
        merit=sum(imagine.similarity(x,y)for x,y in zip(col,self.goal))/self.n
        self.pool.append(State(t,col,kind,mask,merit,origin))
    def run(self,t,origin=None):
        if self.cost>=self.limit or t in self.tried:return
        self.cost+=1;self.tried.add(t)
        col=tuple(eval_term(t,x)for x in self.inputs)
        self.admit(t,col,origin)
    def extend(self,op,parents):
        ts=tuple(p.t for p in parents)
        t=T(op,ts)
        if t in self.tried:return
        self.tried.add(t);self.cost+=1
        col=tuple(primitive(op,v)for v in zip(*(p.col for p in parents)))
        self.admit(t,col)
    def branches_for(self,mask):
        return sorted([t for m,ts in self.branches.items()if m&mask==mask for t in ts[:4]],key=order)[:4]
    def branch(self):
        # A guard and its complement must cover all observed obligations.
        for m,gates in sorted(self.guards.items(),key=lambda z:order(z[1][0])):
            yes=self.branches_for(m);no=self.branches_for(self.full^m)
            if not yes or not no:continue
            for g in gates[:2]:
                for a,b in itertools.product(yes,no):
                    if self.cost>=self.limit:return
                    if a.size+b.size+g.size>17:continue
                    self.run(T("choose",(g,a,b)))
    def inverse(self):
        # Meet in the middle using the residual of every observed equation simultaneously.
        by={tuple(map(atom,p.col)):p for p in self.pool}
        for p in self.pool[:480]:
            if p.kind!=c.INT or not all(type(y)is int for y in self.goal):continue
            for op,sign in (("combine",1),("difference",-1),("product",0)):
                if self.cost>=self.limit:return
                if sign==0:
                    if any(not x or y%x for x,y in zip(p.col,self.goal)):continue
                    diff=tuple(atom(y//x)for x,y in zip(p.col,self.goal))
                else:diff=tuple(atom(sign*(y-x))for x,y in zip(p.col,self.goal))
                q=by.get(diff)
                if q and (p.t.uses or q.t.uses)and p.t.size+q.t.size<13:self.extend(op,(p,q))

def search(rows,knowledge=None,limit=BOUND):
    rows=sorted(rows,key=canonical)
    s=Search(rows,limit)
    memory,prior=knowledge if knowledge else ([],{})
    for i,values in enumerate(zip(*s.inputs,strict=True)):
        s.admit(A(i),tuple(values))
    inputs=list(s.pool)
    for t in CONSTANTS:s.admit(t,(t.atom,)*s.n)
    anchor=list(s.pool)
    for t in memory[:96]:
        if s.cost>=limit:break
        s.run(t,"memory")
    for op,nodes in paths(anchor,0):
        if s.cost>=limit:break
        s.extend(op,nodes)
    for t in lift(inputs,rows):
        if s.cost>=min(680,limit):break
        s.run(t)
    initial=len(anchor)
    seen=set(p.t for p in anchor)
    for layer,(width,frac)in enumerate(((18,.49),(20,.81), (14,.925))):
        nexts=beam([p for p in s.pool[initial:]if p.t not in seen],width,prior)
        if not nexts:break
        if layer==0 and memory:
            for t in memory[:20]:
                for j in sorted(t.uses):
                    if j>=s.d:continue
                    for p in nexts[:5]:
                        if s.cost>=min(880,limit):break
                        q=t.substitute({i:p.t if i==j else A(i)for i in t.uses})
                        if q.size<=14 and not any(w.name in BINDS for w in p.t.parts()):s.run(q,"binding")
        split=len(anchor)
        anchor=anchor[:s.d+len(CONSTANTS)+8]
        split=len(anchor)
        anchor+=nexts
        seen.update(p.t for p in nexts)
        # Cost-guided expansion, independent of task name.
        work=[]
        for i,(op,parents)in enumerate(paths(anchor,split)):
            weight=sum(p.t.size for p in parents)-1.4*prior.get(op,0.)-.34*sum(p.distance for p in parents)
            work.append((weight,i,op,parents))
        work.sort()
        for _,__,op,parents in work:
            if s.cost>=int(frac*limit):break
            s.extend(op,parents)
    s.inverse()
    s.branch()
    require(s.cost<=limit,"Budget")
    terms=list(itertools.islice(valid_terms(s.solutions,s.d),48))
    return terms,dict(tried=s.cost,effects=len(s.seen),partial=s.partial,guards=len(s.guards),
                matches=len(s.solutions),retrieved=len(memory),reused=[i for i,t in enumerate(terms)if t in s.reused])
