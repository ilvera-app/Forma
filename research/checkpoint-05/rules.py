"""Learn small executable rules by observed exact agreement."""
from collections import Counter
from functools import lru_cache

@lru_cache(maxsize=30000)
def unary(a):
    t=a[1:]
    return (a,'s'+t,'n'+str(len(t)),'s'+t[:1],'s'+t[-1:],
            's'+t[1:],'s'+t[:-1],'s'+t[::-1])

def number(a):
    try:return int(a[1:]) if a.startswith('n') else None
    except ValueError:return None

def joint(x,v):
    a,b=x[1:],v[1:]
    yield 's'+a+b
    yield 's'+b+a
    yield 'b'+str(x==v).lower()
    yield 'b'+str(len(a)==len(b)).lower()
    for u,w in [(a,v),(b,x)]:
        for n in (len(w)-1,number(w)):
            for offset in (0,-1,1):
                k=None if n is None else n+offset
                if k is None:
                    yield from (None,)*5
                else:
                    yield 's'+u[:k]
                    yield 's'+u[k:]
                    yield 's'+u[:len(u)-k]
                    yield 's'+u[len(u)-k:]
                    yield 's'+u[k:k+1]

def tests(z):
    return (('value',z),('length',len(z)),('first',z[1:2]),('last',z[-1:]),('type',z[0]))

def one(z,y):
    for k,out in enumerate(unary(z)):
        if out==y:yield ('u',k)
    if len(z)>1 and z[1:] in y[1:]:
        a,_,b=y[1:].partition(z[1:])
        yield ('wrap',y[0]+a,b)
    yield ('constant',y)

def emit(rule,z):
    if rule[0]=='u':return unary(z)[rule[1]]
    if rule[0]=='wrap':return rule[1]+z[1:]+rule[2]
    return rule[1]

def best(counter):
    return counter.most_common(1)[0] if counter else (('constant',None),0)

def fit(train):
    # Test each binary split with the best one-field expression for each leaf.
    singles=[];gates=[];jc=Counter()
    for j in (1,0):
        total=Counter();groups={}
        for x,v,y in train:
            if y is None:continue
            z=(x,v)
            votes=list(one(z[j],y))
            total.update(votes)
            for test in tests(z[1-j]):
                groups.setdefault(test,Counter()).update(votes)
        rule,h=best(total)
        singles.append((h,(j,rule)))
        if h==len(train):continue
        for cond,pos in groups.items():
            r1,n1=best(pos);r2,n2=best(total-pos)
            if min(n1,n2)>=2:gates.append((n1+n2,(j,cond,r1,r2)))
    h,single=max(singles,key=lambda p:p[0])
    gate=single;combo=single
    if h<len(train):
        if gates:
            gh,g=max(gates,key=lambda p:p[0])
            if gh>h+1:gate=g
        for x,v,y in train:
            if y is not None:
                jc.update(k for k,out in enumerate(joint(x,v)) if out==y)
        if jc:
            k,n=jc.most_common(1)[0]
            if n>h:combo=(k,)
    return single,gate,combo

def predict(rule,x,v):
    if len(rule)==1:return tuple(joint(x,v))[rule[0]]
    j=rule[0];z=(x,v)
    if len(rule)==2:return emit(rule[1],z[j])
    return emit(rule[2] if rule[1] in tests(z[1-j]) else rule[3],z[j])

