"""Effect-conditioned proposal search. The vocabulary and renderer remain fixed."""
import itertools,math,time
from collections import Counter,defaultdict
from functools import lru_cache
import numpy as np
from . import apprentice as a
from .paths import canonical,require,key
from .concepts import same
NAMES=tuple(a.ACTIONS)
ACTIONS=tuple(a.ACTIONS.values())
IDS={name:j for j,name in enumerate(NAMES)}


def describe(v):
    seq=isinstance(v,(list,str))
    text=v if isinstance(v,str)else ""
    x=float(v)if not seq else float(len(v))
    return [*(float(a.tag(v)==t)for t in "nfslb"),bool(v),int(x>0),int(x<0),int(x==1),int(x==0),
            math.log1p(abs(x)),min(12,abs(x)),int(x%1==0),int(x%2==0),
            bool(text)and text.isalpha(),text.islower(),text.isupper(),text.isdigit(),
            " "in text,len(text.strip())!=len(text),len(set(v))/max(1,len(v))if seq else 0]


def pair(x,y):
    alike=type(x)==type(y)
    seq=isinstance(x,(list,str))
    together=seq and alike
    left=len(x)if seq else float(x)
    right=len(y)if isinstance(y,(list,str))else float(y)
    d=right-left
    return [alike,same(x,y),isinstance(x,list)and y in x,together and x[:len(y)]==y,
        together and x[len(x)-len(y):]==y,together and x[::-1]==y,together and set(y)<=set(x),
        together and set(x)<=set(y),isinstance(x,str)and isinstance(y,str)and x.lower()==y.lower(),
        d==0,d<0,d>0,d==1,d==-1,abs(left)==abs(right),min(10,abs(d)),
        math.log1p(abs(d)),min(10,abs(left)/max(.01,abs(right))),min(10,abs(right)/max(.01,abs(left)))]


def features(rows):
    # Pool across examples, then arguments. No dependence on source order or symbol names.
    rows=sorted(rows,key=canonical)
    g=[y for x,y in rows]
    targets=np.array(list(map(describe,g)),dtype="f")
    parts=[]
    for col in zip(*(x for x,y in rows)):
        xx=np.asarray([describe(x)+pair(x,y)for x,y in zip(col,g)],dtype="f")
        parts.append(np.r_[xx.mean(0),xx.max(0)-xx.min(0)])
    p=np.asarray(parts)
    return np.r_[len(p),len({canonical(t)for t in g}),targets.mean(0),targets.max(0)-targets.min(0),
                 p.mean(0),p.max(0),p.min(0)].astype("f")


@lru_cache(maxsize=256)
def compatible(kinds):
    kinds=[set(s)for s in kinds]
    return [
       (j,tuple(tuple(i for i,s in enumerate(kinds)if s<=set(v))for v in ins))for j,(ins,_,__)in enumerate(ACTIONS)]


def legal(pool,first=0):
    widths=[x[0].size for x in pool]
    for j,groups in compatible(tuple("".join(sorted(x[2]))for x in pool)):
        if not all(groups):continue
        name=NAMES[j]
        symmetric=ACTIONS[j][2]
        for ix in itertools.product(*groups):
            if max(ix)<first or symmetric and ix[1]<ix[0]:continue
            if len(set(ix))!=len(ix)and name!="({0} * {1})":continue
            if sum(widths[v]for v in ix)>6:continue
            yield j,ix


def weights(params,x):
    z=(x-params["mean"])*params["scale"]
    h=np.maximum(0,z@params["a"]+params["b"])
    logits=h@params["c"]+params["d"]
    return logits.reshape(2,-1)


def propose(rows,model,budget=420,learned=True):
    """Expand actual role bindings only when popped. Cost every attempted expression."""
    rows=sorted(rows,key=canonical)
    pool=a.initial([x for x,y in rows]);goal=tuple(y for x,y in rows)
    out={}
    signatures=set()
    used=0
    if learned:
        role,outer=weights(model,features(rows))
    else:role=outer=np.zeros(len(NAMES))
    def admit(v):
        t,values,types=v
        hit=all(same(x,y)for x,y in zip(values,goal,strict=True))
        if hit:out[t.text]=t
        fp=canonical(values)
        if fp in signatures:return False
        signatures.add(fp)
        return True
    for v in pool:admit(v)
    first=0; origin=len(pool)
    for level in range(3):
        work=[]
        for j,ix in legal(pool,first):
            the_terms=[pool[q][0]for q in ix]
            size=sum(t.size for t in the_terms)
            # Charge longer code without preventing it from entering the queue.
            cost=sum(len(t.text)for t in the_terms)+len(NAMES[j])
            utility=(.34*role[j]+.66*outer[j])if level else role[j]
            work.append((-.86*float(utility)+.8*size+.045*cost,j,ix))
        work.sort()
        candidates=[]
        remaining=budget-used
        limit=remaining if level!=1 else max(1,int(.72*remaining))
        for _,j,ix in work[:limit]:
            item=a.Expr(NAMES[j],tuple(pool[k][0]for k in ix))
            used+=1
            q=a.simulate(item,ix,pool)
            if q is None or not admit(q)or level>=2:continue
            merit=a.similarity(q[1],goal)+.115*float(role[j])-.045*q[0].size
            candidates.append((-merit,q))
        if used>=budget or not candidates:break
        first=len(pool)
        candidates.sort(key=lambda t:(t[0],len(t[1][0].text),t[1][0].text))
        pool.extend(q for _,q in candidates[:6])
    require(used<=budget,"Budget exceeded")
    return sorted(out.values(),key=lambda t:(t.size,len(t.text),t.text))[:36],used
