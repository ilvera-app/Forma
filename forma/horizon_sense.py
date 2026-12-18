"""Stable language and structure sensing. Learned representations remain local."""
import ast,hashlib,math,re,zlib,textwrap
from functools import lru_cache
import numpy as np
from .operations import FAMILIES,context,operation,holes
from .paths import key,require

TOKEN_COUNT=65536
TEXT_WIDTH=52
CODE_WIDTH=96
CONTEXT_WIDTH=44
LABELS=tuple((k,v) for k,ops in FAMILIES.items() for v in ops)
INDEX={item:i for i,item in enumerate(LABELS)}
LABEL_FAMILY={k:[i for i,(tag,_)in enumerate(LABELS) if tag==k]for k in FAMILIES}
VERSION="horizon-sense-1"
WORD=re.compile(r"[A-Za-z][A-Za-z0-9_]{0,80}")
PART=re.compile(r"[A-Z]+(?=[A-Z][a-z]|\b)|[A-Z]?[a-z]+|[0-9]+|[A-Z]+")
STOP=set("a by a an in if of for to or the and at with which from on into as is are should can will for via use return returns that when it this you your but self cls def true false none function class object arguments parameter params optional given using".split())


@lru_cache(maxsize=90000)
def atom(s):return 1+zlib.crc32(s.encode("utf-8","replace"))%(TOKEN_COUNT-1)


@lru_cache(maxsize=60000)
def parts(x):
    return tuple(p for p in (v.lower()for v in PART.findall(x.replace("_"," "))) if p not in STOP and len(p)>1)


def lex(text,n=220):
    return [p for w in WORD.findall(text[:4096])[:n] for p in parts(w)]


def signals(words,width):
    result=[]
    seen=set()
    for w in words:
        t=atom(w)
        if t in seen:continue
        seen.add(t)
        result.append(t)
        if len(result)>=width:break
    return result


def surface(text,width=TEXT_WIDTH):
    words=lex(text,128)
    pairs=["~"+x+" "+y for x,y in zip(words,words[1:])]
    return signals(words[:36]+pairs[:16]+words[36:],width)


def encode_code(name,body):
    a=lex(name)
    b=lex(body)
    lead=["n:"+s for s in a]+a
    terms=lead+b[:88]+["~"+x+" "+y for x,y in zip(b,b[1:])]
    return signals(terms,CODE_WIDTH)


def site_features(f,n,k):
    hints=context(f,n,k)
    extra=[]
    parent={j:p for p in ast.walk(f)for j in ast.iter_child_nodes(p)}
    child=n
    for _ in range(3):
        q=parent.get(child)
        if not q:break
        extra.append("path:"+type(q).__name__+"."+next((name for name,x in ast.iter_fields(q)
                   if x is child or (type(x)is list and child in x)),"node"))
        child=q
    for other,kind in holes(f):
        if other is n:continue
        v=operation(other,kind)
        if (kind,v)in INDEX:extra.append("near:"+v)
    return signals(["kind:"+k]+hints+extra,CONTEXT_WIDTH)


def clean_source(raw):
    t=ast.parse(textwrap.dedent(raw))
    if len(t.body)!=1 or not isinstance(t.body[0],ast.FunctionDef):return None
    f=t.body[0]
    f.decorator_list=[]
    if ast.get_docstring(f)is not None:f.body=f.body[1:]
    if not f.body:return None
    return f


def body_key(f):
    return hashlib.sha256(ast.dump(ast.Module(body=f.body,type_ignores=[]),include_attributes=False).encode()).hexdigest()


def pad(items,width):
    a=np.zeros((len(items),width),dtype=np.int64)
    for i,words in enumerate(items):a[i,:min(width,len(words))]=words[:width]
    return a
