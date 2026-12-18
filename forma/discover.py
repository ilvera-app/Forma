"""Trace induction. Parameters are ordinary literals or learned variables, never Python source."""
from collections import Counter,defaultdict
from functools import lru_cache
import heapq,math,itertools
from .paths import canonical,require,key

CASES=("lower","upper","title","capitalize","swapcase","casefold","strip","rstrip","lstrip")
CHAR=("isalpha","isdigit","isalnum","isspace","isupper","islower")
BUDGET=1200
ASSEMBLY=32000
ERRORS=(ValueError,TypeError,IndexError,OverflowError,UnicodeError,AttributeError)

def apply(x,op):
    k,*p=op
    if k in CASES:return getattr(x,k)()
    if k=="split":return tuple(x.split(p[0]))
    if k=="pick":return x[p[0]]
    if k=="slice":return x[p[0]:p[1]]
    if k=="join":return p[0].join(x)
    if k=="replace":return x.replace(*p)
    if k=="strip":return x.strip(*p)
    if k=="zfill":return x.zfill(p[0])
    if k=="strint":return str(int(x))
    if k=="keep":return "".join(t for t in x if getattr(t,p[0])()==p[1])
    if k=="reverse":return x[::-1]
    raise ValueError("Invalid primitive")

def emit(v,op):
    k,*p=op
    t="("+v+")"
    if k in CASES:return t+"."+k+"()"
    if k=="split":return t+".split("+repr(p[0])+")"
    if k=="pick":return t+"["+str(p[0])+"]"
    if k=="slice":return t+"[" +":".join(""if i is None else str(i) for i in p)+"]"
    if k=="join":return repr(p[0])+".join("+v+")"
    if k=="replace":return t+".replace("+repr(p[0])+","+repr(p[1])+")"
    if k=="zfill":return t+".zfill("+str(p[0])+")"
    if k=="strint":return "str(int("+v+"))"
    if k=="keep":return "''.join(c for c in "+t+" if "+(""if p[1]else"not ")+"c."+p[0]+"())"
    if k=="reverse":return t+"[::-1]"
    raise ValueError("Invalid primitive")

def expr(i,ops):
    v="x"+str(i)
    for op in ops:v=emit(v,op)
    return v

def source(n,parts):
    terms=[repr(ops)if i<0 else expr(i,ops)for i,ops in parts]
    return "def compute("+", ".join("x"+str(i)for i in range(n))+"):\n    return "+" + ".join(terms)+"\n"

def execute(parts,x):
    try:
        out=[]
        for i,p in parts:
            if i<0:out.append(p);continue
            v=x[i]
            for op in p:v=apply(v,op)
            out.append(v)
        return "".join(out)
    except ERRORS:return None

def punctuation(values):
    freq=Counter(ch for v in values for ch in sorted(set(v))if not ch.isalnum())
    return tuple(sorted(freq,key=lambda ch:(-freq[ch],ch))[:10])

def choices(values,out):
    if isinstance(values[0],tuple):
        n=min(map(len,values))
        for k in range(min(n,9)):
            for idx in (k,-k-1):yield ("pick",idx),.73+.085*k
        for sep in out:yield ("join",sep),1.25
        return
    n=min(map(len,values))
    for k in CASES:yield (k,),1.
    yield ("reverse",),1.18
    yield ("strint",),1.3
    for width in range(2,7):yield ("zfill",width),1.28+.03*width
    for k in CHAR:
        for keep in (True,False):yield ("keep",k,keep),1.49
    for sep in punctuation(values):
        yield ("split",sep),.98
        for repl in out:
            if repl!=sep:yield ("replace",sep,repl),1.24
    for k in range(1,min(17,n+1)):
        for idx in (k,-k):
            yield ("slice",None,idx),1.11+.05*k
            yield ("slice",idx,None),1.11+.05*k

def template(ops):
    """Generalize concrete string constants by equality, retaining repeated bindings."""
    symbols={};pattern=[]
    for op in ops:
        if op[0]in ("split","join","replace"):
            args=[symbols.setdefault(v,"$"+str(len(symbols)))if v else ""for v in op[1:]]
            pattern.append((op[0],*args))
        else:pattern.append(op)
    return tuple(pattern)

def bind(pattern,values,out):
    slots=sorted({v for op in pattern for v in op[1:]if type(v)is str and v.startswith("$")})
    if len(slots)>2:return
    alphabet=tuple(dict.fromkeys((*punctuation(values),*out)))
    for assignment in itertools.permutations(alphabet,len(slots)):
        params=dict(zip(slots,assignment))
        yield tuple(tuple(params.get(v,v)for v in op)for op in pattern)

def cost(ops):
    return sum(.79+.065*sum(min(abs(t),18)for t in op[1:]if type(t)is int)+
               (.49 if op[0] in ("slice","keep","replace","zfill")else 0.)for op in ops)

def grow(rows,library=(),budget=BUDGET,attention=None,depth=4):
    """Generate effects. Charge each primitive over a demonstration column once per attempted edge."""
    columns=list(zip(*(x for x,y in rows),strict=True))
    targets=tuple(y for x,y in rows)
    out=("",*punctuation(targets))
    counter=itertools.count()
    agenda=[];emitted=set();seen=set();hits=defaultdict(list)
    work=0;expanded=0;retrieved=0
    def push(weight,j,prefix,values,steps,origin):
        heapq.heappush(agenda,(weight,next(counter),j,prefix,values,steps,origin))
    for j,col in enumerate(columns):push(0.,j,(),col,(),-1)
    while agenda and work<budget:
        weight,_,j,prefix,values,steps,origin=heapq.heappop(agenda)
        ops=prefix+steps
        if (j,ops)in emitted:continue
        if work+len(steps)>budget:continue
        emitted.add((j,ops))
        try:
            for op in steps:
                work+=1
                values=tuple(apply(v,op)for v in values)
                if any(len(v)>512 for v in values):raise ValueError("Size")
        except ERRORS:continue
        if origin>=0:retrieved+=1
        seq=isinstance(values[0],str)
        if seq and any(values) and all(t in y for t,y in zip(values,targets)):
            if len(set(values))>1 or values==targets:
                prior=0. if origin<0 else library[origin]["credit"]
                score=1.1+cost(ops)-min(.98,prior)+.025*len(expr(j,ops))
                hits[values].append((score,j,ops,origin))
        if values in seen or len(ops)>=depth:continue
        seen.add(values)
        if expanded>=96:continue
        expanded+=1
        if seq and library and len(ops)<=1:
            for h,item in enumerate(library):
                path=item["ops"]
                if len(path)+len(ops)>depth:continue
                for route in bind(path,values,out):
                    push(weight+max(.55,cost(route)*.78-item["credit"]),j,ops,values,route,h)
        for op,price in choices(values,out):
            if ops and op==ops[-1]and op[0]in CASES:continue
            if attention:price-=attention.get(op[0],0.)
            push(weight+price,j,ops,values,(op,),origin)
    for matches in hits.values():matches.sort(key=lambda t:(t[0],t[1],repr(t[2])))
    return hits,dict(attempts=work,expanded=expanded,retrieved=retrieved)

def induce(rows,budget=5400):
    """Only credit a multi-step trace that produces a varying observed fragment."""
    hits,stats=grow(rows,(),budget,depth=4)
    goal=tuple(y for _,y in rows)
    found={}
    for values,options in hits.items():
        score,j,path,_=options[0]
        if len(path)<2 or len(set(values))<2:continue
        if not all(values):continue
        reward=sum(len(v)/max(1,len(y))for v,y in zip(values,goal))/len(goal)
        reward+=1. if values==goal else 0.
        token=template(path)
        if token not in found or reward>found[token][0]:
            found[token]=(reward,j,path)
    return [(t,*r)for t,r in sorted(found.items(),key=lambda z:(-z[1][0],repr(z[0])))[:25]],stats

def consolidate(traces):
    merged=defaultdict(list)
    for task,items in sorted(traces.items()):
        for ops,reward,j,path in items:
            t=tuple(tuple(v)for v in ops)
            merged[t].append((task,reward,j,path))
    ranked=[]
    for ops,proof in merged.items():
        support=len(proof)
        utility=sum(v[1]for v in proof)/math.sqrt(len(ops))
        if support<2:continue
        credit=min(1.,.34+.3*math.log1p(utility))
        ranked.append(dict(ops=ops,support=support,utility=utility,credit=credit,proof=proof))
    return sorted(ranked,key=lambda r:(-r["utility"],repr(r["ops"])))[:48]
