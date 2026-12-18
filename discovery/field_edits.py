"""A single local edit is an experiment, never a proof. Mine reusable expression contexts."""
from .field_lab import *
import collections,itertools,difflib,re,math
from intent_core.algebra import semantic

BASIC=["str(_v)","int(_v)","float(_v)","list(_v)","bool(_v)","abs(_v)","(_v or '')",
       "(_v or 0)","(_v or [])","(_v or {})","(_v is not None)","(_v is None)",
       "(_v + 1)","(_v - 1)","(_v.strip())","(_v.lower())","(_v.upper())"]
def abstract(node):
    if isinstance(node,ast.Call)and not node.keywords:
        if isinstance(node.func,ast.Name)and len(node.args)==1 and isinstance(node.args[0],ast.Name)and node.func.id in {
            'int','str','float','bool','abs','list','tuple','set','dict','len','round','sorted','repr','iter','sum','min','max','reversed'}:
            return node.func.id+"(_v)"
        if isinstance(node.func,ast.Attribute)and isinstance(node.func.value,ast.Name)and not node.args and node.func.attr in {
            'strip','lstrip','rstrip','lower','upper','title','capitalize','casefold','copy','items','keys','values','split','isalpha','isdigit','isnumeric','isdecimal'}:
            return "_v."+node.func.attr+"()"
    if isinstance(node,ast.BinOp)and isinstance(node.left,ast.Name)and isinstance(node.right,ast.Constant)and type(node.right.value)is int and abs(node.right.value)<=3 and isinstance(node.op,(ast.Add,ast.Sub,ast.Mult,ast.FloorDiv,ast.Mod)):
        return ast.unparse(ast.BinOp(ast.Name(id='_v',ctx=ast.Load()),node.op,node.right))
    if isinstance(node,ast.Subscript)and isinstance(node.value,ast.Name)and ast.unparse(node.slice)in ("1:","0","-1",":-1","::-1"):
        return "_v["+ast.unparse(node.slice)+"]"

def corpus(files):
    counts=Counter()
    for path in sorted(p for p in files if "test"not in p.lower()and len(files[p])<240000):
        try:t=ast.parse(files[path])
        except (ValueError,SyntaxError,RecursionError):continue
        for n in ast.walk(t):
            form=abstract(n)
            if form:counts[form]+=1
    return counts

def offsets(s):
    out=[0]
    for line in s.splitlines(keepends=True):out.append(out[-1]+len(line))
    return out

def bounds(s,starts,n):
    def loc(i,j):return starts[i-1]+len(s[starts[i-1]:starts[i]].encode()[:j].decode())
    return loc(n.lineno,n.col_offset),loc(n.end_lineno,n.end_col_offset)

def candidates(files,example,forms):
    plan,r=example['p'],example['r']
    trace={tuple(t):i for i,t in enumerate(reversed(r["lines"]))}
    if not trace:return []
    dist={}
    for i,(p,line)in enumerate(reversed(r["lines"])):
        if p not in files:continue
        dist.setdefault((p,line),i)
    out={}
    def offer(a,b,v,name,boost):
        if not v or v==s[a:b]or len(v)>400 or b<=a or '\n'in s[a:b]:return
        edit=(path,a,b,v)
        score=boost-2*math.log(1+rank)-.015*len(v)
        if edit not in out or score>out[edit][0]:out[edit]=(score,name)
    mismatch=None
    if r.get("kind")=="str"and plan["op"]=="equal":
        try:
            a,b=ast.literal_eval(r["representation"]),ast.literal_eval(plan["want"])
            if isinstance(b,str)and len(a)+len(b)<500 and a!=b:
                mismatch=[(a[i:j],b[k:l])for op,i,j,k,l in difflib.SequenceMatcher(None,a,b).get_opcodes()if op!="equal"]
        except Exception:pass
    for path in sorted({p for p,i in dist}):
        s=files[path]
        try:t=ast.parse(s)
        except (ValueError,SyntaxError,RecursionError):continue
        start=offsets(s)
        lines=[line for p,line in dist if p==path]
        for n in ast.walk(t):
            if not isinstance(n,ast.expr)or not hasattr(n,"lineno"):continue
            if hasattr(n,"ctx")and not isinstance(n.ctx,ast.Load):continue
            rank=dist.get((path,n.lineno))
            if rank is None and not (mismatch and isinstance(n,ast.Constant)):continue
            lo,hi=bounds(s,start,n)
            raw=s[lo:hi]
            if isinstance(n,ast.Constant):
                v=n.value
                if isinstance(v,str)and mismatch and 0<len(v)<100:
                    for before,after in mismatch:
                        if not before or before not in v or len(after)>24:continue
                        if rank is None:rank=100
                        if after and len(after)>3 and v==before and len(before)>8:continue
                        offer(lo,hi,repr(v.replace(before,after)),"align_literal",14+5*int(v==before))
                if rank is None:continue
                if type(v)is int and -2<=v<=10:
                    for q in {0,1,v+1,v-1}:offer(lo,hi,str(q),"boundary",10)
                if type(v)is bool:offer(lo,hi,str(not v),"polarity",11)
                continue
            if len(raw)>140 or "\n"in raw:continue
            if isinstance(n,(ast.Compare,ast.BoolOp,ast.BinOp)):
                alternatives={"==":["!=","is"],"!=":["==","is not"],"is":["is not","=="],"is not":["is","!="],"<":["<=",">"],">":[">=","<"],">=":[">","<="],"<=":["<",">="],"or":["and"],"and":["or"],"+":["-"],"-":["+"],"/":["//"],"//":["/"]}
                if isinstance(n,ast.BoolOp):left,right=n.values[:2]
                elif isinstance(n,ast.BinOp):left,right=n.left,n.right
                else:left,right=n.left,n.comparators[0]
                a=bounds(s,start,left)[1];b=bounds(s,start,right)[0]
                for op in alternatives.get(s[a:b].strip(),[]):offer(a,b," "+op+" ","relation",12)
            if isinstance(n,ast.IfExp):
                offer(lo,hi,f"({ast.unparse(n.orelse)} if {ast.unparse(n.test)} else {ast.unparse(n.body)})","swap",11)
            if isinstance(n,ast.UnaryOp)and isinstance(n.op,ast.Not):offer(lo,hi,ast.unparse(n.operand),"polarity",11)
            if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id in ("int","float","round","str","bool","list","tuple","set","dict","abs","max","min"):
                for alt in (("min","max")if n.func.id in ("min","max")else ("float","int","str","round")):
                    a,b=bounds(s,start,n.func)
                    offer(a,b,alt,"substitute:"+alt,14)
            if isinstance(n,(ast.Name,ast.Attribute,ast.Call,ast.Subscript))and raw not in ("self","cls")and len(raw)<60:
                for form in forms:
                    boost=7
                    if r.get("error")and rank<3:boost+=3
                    if "Index" in r.get("error","")and "or" in form:boost+=3
                    if form.startswith(("int(","float(","str("))and r.get("error")in ("ValueError","TypeError"):boost+=2
                    offer(lo,hi,form.replace("_v","("+raw+")"),form,boost)
    candidates=[]
    for edit,(score,name)in sorted(out.items(),key=lambda z:(-z[1][0],z[0])):
        path,a,b,v=edit
        candidates.append(dict(edit=edit,op=name,score=round(score,4),context=key([path,files[path][a:b]])))
    return candidates[:1500]
