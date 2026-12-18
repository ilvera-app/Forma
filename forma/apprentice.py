"""Experimental anonymous synthesis. The grammar has no task or project identifiers.

An action consists of an operator id and bound input roles. Printing Python
is separate from computing candidate effects. Literal thresholds come from
the small fixed starting vocabulary, never from test outputs.
"""
from __future__ import annotations
from dataclasses import dataclass
from functools import cached_property
from collections import Counter
import math,operator as op,itertools
import numpy as np
from .paths import key,canonical,require
from .concepts import same,value,Outside

ACTIONS={}
def add(t,types,fn,*,symmetric=False):
    ACTIONS[t]=(types,fn,symmetric)


def tag(v):
    return {int:"n",float:"f",str:"s",list:"l",bool:"b"}[type(v)]


N="nf";C="sl";A="nfsbl"
for k in ("lower","upper","swapcase","capitalize","title","casefold","strip","rstrip","lstrip",
          "isalpha","isalnum","isdecimal","isdigit","isnumeric","isprintable","isupper","islower",
          "isspace","istitle","isascii","isidentifier","split","splitlines"):
    add("({0})."+k+"()",("s",),getattr(str,k))
for k in ("strip","rstrip","lstrip","split","rsplit","find","rfind","startswith","endswith",
          "removeprefix","removesuffix"):
    add("({0})."+k+"({1})",("s","s"),getattr(str,k))
for fixed in (" ","-","_",",",".","/","\n",":"):
    add("({0}).split("+repr(fixed)+")",("s",),lambda a,b=fixed:a.split(b))
    add("({0}).replace("+repr(fixed)+", '')",("s",),lambda a,b=fixed:a.replace(b,""))
for sep in (""," ","-","_",",","\n","/"):
    add(repr(sep)+".join({0})",("l",),lambda a,b=sep:b.join(a))
add("({0}).join({1})",("s","l"),str.join)
add("({0}).replace({1}, {2})",("s","s","s"),str.replace)
for k in ("ljust","rjust","center","zfill"):
    add("({0})."+k+"({1})",("s","n"),getattr(str,k))
    if k!="zfill":add("({0})."+k+"({1}, {2})",("s","n","s"),getattr(str,k))
for k,f,T in [("str",str,A),("int",int,"snfb"),("float",float,"snf"),("bool",bool,A),("abs",abs,N),
              ("round",round,N),("len",len,C),("sum",sum,"l"),("min",min,C),("max",max,C),
              ("sorted",sorted,C),("list",list,C),("any",any,C),("all",all,C),("ord",ord,"s"),
              ("bin",bin,"n"),("hex",hex,"n")]:
    add(k+"({0})",(T,),f)
for cat,typ in (("int",int),("str",str),("list",list),("float",float),("bool",bool)):
    add("isinstance({0}, "+cat+")",(A,),lambda a,t=typ:isinstance(a,t))
for k in ("floor","ceil","sqrt","trunc","isfinite","isqrt","degrees","radians","log","log10"):
    add("math."+k+"({0})",(N,),getattr(math,k))
add("round({0}, {1})",(N,"n"),round)
add("math.gcd({0}, {1})",("n","n"),math.gcd,symmetric=True)
add("-({0})",(N,),op.neg)
add("not ({0})",(A,),op.not_)
add("({0})[::-1]",(C,),lambda x:x[::-1])
add("list(dict.fromkeys({0}))",(C,),lambda x:list(dict.fromkeys(x)))
add("sorted({0}, reverse=True)",(C,),lambda x:sorted(x,reverse=True))
add("[v for v in {0} if v]",("l",),lambda x:[v for v in x if v])
add("len(set({0}))",(C,),lambda x:len(set(x)))
for k in (0,1,-1,2):
    for sign,fn in [("==",op.eq),("!=",op.ne),("<",op.lt),(">",op.gt),(">=",op.ge),("<=",op.le),
                    ("+",op.add),("-",op.sub),("*",op.mul),("%",op.mod),("//",op.floordiv)]:
        if not k and sign in ("*","%","//","+","-"):continue
        add("({0} "+sign+" "+str(k)+")",(N,),lambda x,a=k,f=fn:f(x,a))
    add("({0})["+str(k)+"]",(C,),lambda x,i=k:x[i])
    if k:
        add("({0})[:"+str(k)+"]",(C,),lambda x,i=k:x[:i])
        add("({0})["+str(k)+":]",(C,),lambda x,i=k:x[i:])
for sign,fn,T in [("==",op.eq,A),("!=",op.ne,A),("<",op.lt,A),(">",op.gt,A),("<=",op.le,A),
                  (">=",op.ge,A),("+",op.add,A),("-",op.sub,N),("*",op.mul,N),("/",op.truediv,N),
                  ("//",op.floordiv,N),("%",op.mod,N)]:
    add("({0} "+sign+" {1})",(T,T),fn,symmetric=sign in ("==","!=","*"))
for k,fn in (("min",min),("max",max)):
    add(k+"({0}, {1})",(A,A),fn,symmetric=True)
add("({0} * {1})",(A,"n"),op.mul)
add("({0})[:{1}]",(C,"n"),lambda a,b:a[:b])
add("({0})[{1}:]",(C,"n"),lambda a,b:a[b:])
add("({0})[-{1}:]",(C,"n"),lambda a,b:a[-b:])
add("({0})[:-{1}]",(C,"n"),lambda a,b:a[:-b])
add("({0})[{1}]",(C,"n"),op.getitem)
add("({0})[{1}:{2}]",(C,"n","n"),lambda a,b,c:a[b:c])
add("({0}).count({1})",(C,A),lambda a,b:a.count(b))
add("({0}).index({1})",(C,A),lambda a,b:a.index(b))
add("({1} in {0})",(C,A),op.contains)
add("[v for v in {0} if v != {1}]",("l",A),lambda a,b:[v for v in a if v!=b])
for s,fn in [("in",lambda a,b:a in b),("not in",lambda a,b:a not in b)]:
    add("[v for v in {0} if v "+s+" {1}]",("l","l"),lambda a,b,f=fn:[i for i in a if f(i,b)])


@dataclass(frozen=True)
class Expr:
    name:str|int
    args:tuple=()
    @cached_property
    def text(self):
        if not self.args:return "x"+str(self.name)
        raw=self.name.format(*(v.text for v in self.args))
        return "("+raw+")"if self.name.startswith("not ")else raw
    @cached_property
    def size(self):return 1+sum(v.size for v in self.args)
    @cached_property
    def roles(self):
        return frozenset().union(*(v.roles for v in self.args)) if self.args else frozenset([self.name])
    def call(self,row):
        if not self.args:return row[self.name]
        return apply(self.name,[t.call(row)for t in self.args])
    def source(self,n):
        return ("import math\n"if"math."in self.text else "")+"def compute("+", ".join("x"+str(i)for i in range(n))+"):\n    return "+self.text+"\n"


def apply(name,x):
    if any(type(v)is int and abs(v)>4096 for v in x)and any(k in name for k in ("just(","center(","zfill("," * ","round(")):
        raise Outside("Repetition cap")
    if " * "in name and type(x[0])in (list,str)and len(x[0])*x[1]>4096:raise Outside("Repeat")
    if ".replace(" in name and len(x)==3 and len(x[0])*len(x[2])>20000:raise Outside("Replacement")
    if ".join("in name and len(x)==2 and len(x[0])*len(x[1])>16000:raise Outside("Join")
    return value(ACTIONS[name][1](*x))


ERRORS=(ValueError,TypeError,ArithmeticError,LookupError,UnicodeError)


def options(pool,first=0):
    # Draw once per distinct argument ordering. Never refer to observed outputs.
    for name,(ins,fn,sym)in ACTIONS.items():
        indexes=[[i for i,(_,__,t)in enumerate(pool)if t and t<=set(types)]for types in ins]
        if not all(indexes):continue
        for parts in itertools.product(*indexes):
            if max(parts)<first or sym and parts[0]>parts[1]:continue
            if len(set(parts))<len(parts)and name!="({0} * {1})":continue
            ts=tuple(pool[i][0]for i in parts)
            if sum(t.size for t in ts)>6:continue
            yield Expr(name,ts),parts

def initial(rows):
    return [(Expr(j),tuple(col),set(map(tag,col))) for j,col in enumerate(zip(*rows,strict=True))]


def simulate(t,parts,pool):
    try:
        cols=tuple(pool[i][1] for i in parts)
        values=tuple(apply(t.name,x)for x in zip(*cols,strict=True))
        return (t,values,set(map(tag,values)))
    except ERRORS:return None


def similarity(ys,goal):
    best=0.
    for a,b in zip(ys,goal):
        if same(a,b):best+=1.;continue
        if type(a)!=type(b):continue
        if isinstance(a,(list,str)):
            c=Counter(a);d=Counter(b)
            best+=.1+.36*sum((c&d).values())/max(len(a),len(b),1)+.26*(len(a)==len(b))
        elif type(a)in (int,float):best+=.45/(1+abs(a-b))
    return best/len(goal)


def search(rows,budget=420):
    """Retain matching programs and representations of different intermediate effects."""
    rows=sorted(rows,key=canonical)
    args=[x for x,y in rows];goal=[y for x,y in rows]
    pool=initial(args)
    seen=set();solutions={};tries=0
    done=set()
    def retain(t,ys,types):
        k=canonical(ys)
        if all(same(x,y)for x,y in zip(ys,goal,strict=True)):
            solutions[t.text]=t
        if k not in seen:
            seen.add(k)
            return True
        return False
    for v in pool:retain(*v)
    first=0
    for level in range(3):
        work=[]
        for t,idx in options(pool,first):
            if t.text in done:continue
            work.append((t,idx))
        # Prefer shorter links and actual participant coverage.
        work.sort(key=lambda x:(x[0].size,-len(x[0].roles),len(x[0].text),x[0].text))
        proposals=[]
        for t,idx in work:
            if tries>=budget:break
            tries+=1;done.add(t.text)
            z=simulate(t,idx,pool)
            if z and retain(*z) and level<2:
                score=similarity(z[1],goal)
                proposals.append((score,z))
        if tries>=budget or not proposals:break
        first=len(pool)
        proposals.sort(key=lambda item:(-item[0],item[1][0].size,len(item[1][0].text),item[1][0].text))
        pool.extend(x for _,x in proposals[:8])
    return sorted(solutions.values(),key=lambda t:(t.size,len(t.text),t.text))[:36],tries


def probes(rows):
    from .reason import interventions
    from .imagine import Situation
    return interventions(Situation(sorted(rows,key=canonical)),20)


def represent(choices,rows):
    given=sorted(rows,key=canonical)
    target=[y for _,y in given]
    columns=list(zip(*(x for x,_ in given),strict=True))
    cols=len(columns)
    trial=probes(given)
    def outcomes(t):
        result=[]
        for row in trial:
            try:result.append(canonical(t.call(row)))
            except ERRORS:result.append(None)
        return result
    tables=list(map(outcomes,choices))
    size=max(1,len(trial))
    votes=[Counter(col)for col in zip(*tables)]
    observed={canonical(y)for y in target}
    def each(t,out):
        available=[v for v in out if v is not None]
        agreement=[h[v]/len(choices)for h,v in zip(votes,out)]
        flags=[sum(v==canonical(x[j])for v,x in zip(out,trial))/size for j in range(cols)]
        vector=[t.size,len(t.text),len(t.roles),len(t.roles)/cols,cols,len(target),len(observed),
            len(available)/size,len(set(available))/size,len(set(available)-observed)/size,
            sum(x in observed for x in available)/size,sum(agreement)/size,min(agreement,default=0),
            max(flags),sum(flags),len(choices),t.text.count("["),t.text.count("0"),t.text.count("1"),
            len(t.args),sum(c==target for c in map(list,columns)),len({tag(y)for y in target})]
        vector.extend(sum(tag(v)==tt for v in target)/len(target)for tt in A)
        vector.extend(sum(tag(v)==tt for c in columns for v in c)/(len(target)*cols)for tt in A)
        vector.extend(float(t.name==k)for k in ACTIONS)
        return vector
    return np.array([each(t,y)for t,y in zip(choices,tables)],dtype="f")


def predict(rows,model,budget=420):
    choices,used=search(rows,budget)
    n=len(rows[0][0])
    if not choices:return dict(simple=None,learned=None,used=used,admitted=0,probes=0)
    scores=model.predict_proba(represent(choices,rows))[:,1]
    ix=int(np.argmax(scores))
    return dict(simple=choices[0].source(n),learned=choices[ix].source(n),used=used,admitted=len(choices),
                probes=len(probes(rows))*len(choices),confidence=float(scores[ix]),index=ix)


def save_forest(model,path):
    from .mind import pack
    starts=[];records=[]
    for classifier in model.estimators_:
        start=len(records)
        starts.append(start)
        tree=classifier.tree_
        for i in range(tree.node_count):
            v=tree.value[i,0]
            records.append([tree.feature[i],tree.threshold[i],tree.children_left[i]+start,
                            tree.children_right[i]+start,v[1]/v.sum()])
    pack(path,roots=starts,nodes=records)


class Forest:
    def __init__(self,path):
        with np.load(path,allow_pickle=False)as data:
            self.roots=data["roots"]
            self.nodes=data["nodes"]

    def predict_proba(self,x):
        p=[]
        for start in range(0,len(x),128):
            a=x[start:start+128]
            row=np.arange(len(a))[:,None]
            index=np.tile(self.roots,(len(a),1))
            for _ in range(128):
                node=self.nodes[index]
                field=node[:,:,0].astype(int)
                if (field<0).all():break
                index=np.where(field<0,index,np.where(a[row,field]<=node[:,:,1],node[:,:,2],node[:,:,3])).astype(int)
            else:raise ValueError("Malformed forest")
            p.extend(node[:,:,4].mean(1))
        return np.column_stack((1-np.asarray(p),p))
