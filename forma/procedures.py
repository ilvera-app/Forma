"""Synthesize executable relation transformations from examples. All operations are total
except for an unproductive/cycling iteration, which is an explicit failure.
"""
from functools import lru_cache
from collections import Counter
import time
from .paths import require,key


class Board:
    """Pack independent square relations into disjoint bit ranges for parallel evaluation."""
    def __init__(self,n,count):
        require(1<=n<=64 and 0<count<=256,"Invalid board")
        self.n=n
        self.width=n*n
        self.count=count
        self.full=(1<<(self.width*count))-1
        self.block=(1<<self.width)-1
        self.copies=self.full//self.block
        self.unit=sum(1<<(j*(n+1)) for j in range(n))*self.copies
        self.row=(1<<n)-1
        self.col=self.block//self.row
        self.filters=[(self.col<<j)*self.copies for j in range(n)]
        self.rows=[(self.row<<(j*n))*self.copies for j in range(n)]
        self.diag=[(sum(1<<(i*n+j) for i in range(n)for j in range(n)if j-i==l)*self.copies,
                    l*(n-1))for l in range(1,n)]

    def pack(self,values):
        require(len(values)==self.count and all(type(x)is int and 0<=x<=self.block for x in values),"Bad relation")
        return sum(x<<(i*self.width)for i,x in enumerate(values))

    def unpack(self,value):
        return [(value>>(i*self.width))&self.block for i in range(self.count)]

    def transpose(self,v):
        result=v&self.unit
        for mask,shift in self.diag:
            result|=((v&mask)<<shift)|((v>>shift)&mask)
        return result

    def product(self,x,y):
        out=0
        for j in range(self.n):
            out|=(((x&self.filters[j])>>j)*self.row)&(((y&self.rows[j])>>(j*self.n))*self.col)
        return out

    def execute(self,p,x):
        if p=="x":return x
        if p=="i":return self.unit
        op=p[0]
        if op=="loop":
            current=x
            # A convergence bound, not a prescribed update or output.
            for _ in range(self.width+2):
                after=self.execute(p[1],current)
                if after is None:return None
                if current==after:return current
                current=after
            return None
        a=self.execute(p[1],x)
        if a is None:return None
        if op=="t":return self.transpose(a)
        if op=="not":return self.full^a
        if op=="call":return self.execute(p[2],a)
        b=self.execute(p[2],x)
        if b is None:return None
        if op=="and":return a&b
        if op=="or":return a|b
        if op=="xor":return a^b
        if op=="mul":return self.product(a,b)
        raise ValueError(op)


def expand(p,x="x"):
    if p=="x":return x
    if p=="i":return "i"
    if p[0]=="call":return expand(p[2],expand(p[1],x))
    if p[0]=="loop":
        # A loop binds its own x. Retain the application to a nontrivial initial value.
        body=("loop",expand(p[1]))
        return body if x=="x" else ("call",x,body)
    return (p[0],*(expand(q,x) for q in p[1:]))


def size(p):
    return 1 if isinstance(p,str) else 1+sum(size(t)for t in p[1:])


def loops(p):
    return 0 if isinstance(p,str) else int(p[0]=="loop")+sum(loops(t) for t in p[1:])


def search(n,pairs,library=(),*,limit=18000,allow_loop=True):
    """Enumerate by description length, merging observed behaviors. Search receives only pairs."""
    start=time.perf_counter_ns()
    b=Board(n,len(pairs))
    x=b.pack([p[0]for p in pairs])
    target=b.pack([p[1]for p in pairs])
    known={}
    levels=[[]]
    tried=0
    cycle=0
    answer=None
    reused=Counter()
    def admit(v,p):
        nonlocal tried,cycle,answer
        tried+=1
        if v is None:cycle+=1
        elif v not in known:
            known[v]=p
            levels[-1].append((v,p))
            if v==target:answer=p
        if answer or tried>=limit:raise StopIteration
    try:
        levels.append([])
        admit(x,"x")
        admit(b.unit,"i")
        for cost in range(2,18):
            levels.append([])
            for v,p in levels[cost-1]:
                admit(b.transpose(v),("t",p))
                admit(b.full^v,("not",p))
                for idx,skill in enumerate(library):
                    if v==b.unit:continue
                    z=b.execute(skill,v)
                    if z is not None and z not in known:reused[idx]+=1
                    admit(z,("call",p,skill))
                if allow_loop and cost>=4 and not loops(p) and v!=x:
                    # Avoid cycles by rejecting undefined loops before they become reusable.
                    update=("loop",p)
                    admit(b.execute(update,x),update)
            for left in range(1,cost//2+1):
                right=cost-1-left
                if right<left:continue
                for a,p in levels[left]:
                    for c,q in levels[right]:
                        if left==right and a>c:continue
                        if a!=c:
                            admit(a&c,("and",p,q))
                            admit(a|c,("or",p,q))
                            admit(a^c,("xor",p,q))
                        admit(b.product(a,c),("mul",p,q))
                        if a!=c:admit(b.product(c,a),("mul",q,p))
    except StopIteration:pass
    return dict(program=answer,tried=tried,distinct=len(known),cycles=cycle,
          new_dimensions=sum(reused.values()),time_ns=time.perf_counter_ns()-start)


def execute(program,n,matrices):
    if not program:return None
    b=Board(n,len(matrices))
    v=b.execute(program,b.pack(matrices))
    return None if v is None else b.unpack(v)
