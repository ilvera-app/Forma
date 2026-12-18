"""Behavior-directed edit search. No access to developer revisions, labels or commit paths."""
from discovery.delta_memory import Protected
from discovery.consequence_space import describe
from discovery.delta_code import tokenize_line,model,code
from discovery.field_think import outcomes,normalize,judge,Counter
from discovery.field_edits import candidates,BASIC,bounds,offsets
from forma.paths import key,require
from collections import defaultdict
import ast,math,numpy as np,functools

@functools.lru_cache(maxsize=1)
def learned():return model()

def catalogue(packet):
    files=packet["source"]
    p=packet["test"]
    r=packet["baseline"]
    trace={}
    for i,(path,line)in enumerate(reversed(r["lines"])):
        if path in files and path not in ("setup.py",):trace.setdefault((path,line),i)
    proposals={}
    def add(edit,op,bias):
        path,lo,hi,text=edit
        body=files[path]
        if len(text)>150 or body[lo:hi]==text or not(0<=lo<hi<=len(body)):return
        line=body.count("\n",0,lo)+1
        if (path,line)not in trace:return
        if "\n"in body[lo:hi]:return
        d=trace[path,line]
        prior=bias/(1+.18*math.log(1+d))
        rec=dict(lo=lo,hi=hi,text=text,op=op,line=line,weight=prior,edit=list(edit))
        if tuple(edit)not in proposals or proposals[tuple(edit)]["weight"]<prior:proposals[tuple(edit)]=rec
    try:
        for e in candidates(files,dict(p=p,r=r),BASIC):
            add(e["edit"],e["op"],min(1.25,max(.4,e["score"]/13)))
    except Exception:pass
    for path in sorted({p for p,l in trace}):
        body=files[path]
        try:tree=ast.parse(body)
        except (ValueError,SyntaxError):continue
        lines=body.splitlines()
        starts=offsets(body)
        for loc,line in trace:
            if loc!=path or line>len(lines):continue
            txt=lines[line-1]
            lo=starts[line-1]+len(txt)-len(txt.lstrip())
            ts=tokenize_line(txt.strip())
            if not ts or ts[0]in ["def","class","from","import"]or len(ts)>32:continue
            for seq,weight in learned().predict(ts,6):
                add((path,lo,lo+len(txt.strip()),code(seq)),"induced",min(1.3,.55+.19*math.log1p(weight)))
        for n in ast.walk(tree):
            if (path,getattr(n,"lineno",None))not in trace:continue
            if not isinstance(n,(ast.If,ast.Compare,ast.Return,ast.BoolOp,ast.BinOp,ast.Call,ast.Subscript,ast.IfExp,ast.Constant)):continue
            target=n.test if isinstance(n,ast.If)else n
            lo,hi=bounds(body,starts,target)
            def offer(text,op,bias=1.):add((path,lo,hi,text),op,bias)
            if isinstance(n,ast.If):
                offer("not ("+body[lo:hi]+")","invert",1.3)
                for v in ("False","True"):offer(v,"branch",.9)
            if isinstance(n,ast.Constant) and isinstance(n.value,bool):offer(str(not n.value),"constant",1.35)
            if isinstance(n,ast.Compare):
                for rel in [ast.Eq,ast.NotEq,ast.Gt,ast.Lt,ast.GtE,ast.LtE]:
                    if len(n.ops)==1 and type(n.ops[0])!=rel:
                        offer("("+ast.unparse(ast.Compare(n.left,[rel()],n.comparators))+")","compare/"+rel.__name__,1.2)
            if isinstance(n,ast.Return)and n.value is not None:
                if isinstance(n.value,ast.Constant)and isinstance(n.value.value,bool):offer("return "+str(not n.value.value),"return",1.3)
                if isinstance(n.value,ast.Call)and n.value.args:offer("return "+ast.unparse(n.value.args[0]),"unwrap")
            if isinstance(n,(ast.BinOp,ast.BoolOp,ast.IfExp)):
                parts=n.values if isinstance(n,ast.BoolOp)else [n.left,n.right]if isinstance(n,ast.BinOp)else [n.body,n.orelse]
                for child in parts:offer("("+ast.unparse(child)+")","project",1.1)
            if isinstance(n,ast.Call):
                if isinstance(n.func,ast.Attribute)and not n.args:offer(ast.unparse(n.func.value),"unwrap")
                if len(n.args)==1:offer(ast.unparse(n.args[0]),"unwrap")
                for i in range(len(n.keywords)):
                    offer(ast.unparse(ast.Call(n.func,n.args,n.keywords[:i]+n.keywords[i+1:])),"drop_keyword",.7)
            if isinstance(n,ast.Subscript)and isinstance(n.ctx,ast.Load):
                offer(ast.unparse(n.value),"unwrap",.8)
    grouped=defaultdict(list)
    for e in proposals.values():grouped[e["edit"][0]].append(e)
    result=[]
    vectors=[]
    for path,group in grouped.items():
        visits=[[line for f,line in r["lines"]if f==path]]+[[line for f,line in c["lines"]if f==path]for c in packet["controls"]]
        vectors.append(describe(files[path],([0]+[1]*(len(visits)-1),visits),group))
        result.extend(group)
    return result,np.vstack(vectors)if vectors else None

def rank(data,net,limit):
    entries,x=data
    if not entries:return []
    values=net.rank(x)
    scores=.35*x[:,1]+values+.08*(x[:,2]-x[:,3])
    seen=Counter()
    for_order=[]
    for j in np.argsort(-scores,kind="stable"):
        e=entries[j]
        loc=(e["edit"][0],e["line"])
        kind=e["op"].partition("/")[0]
        u=scores[j]-.045*math.log1p(seen[kind])-.04*math.log1p(seen[loc])
        seen[kind]+=1
        seen[loc]+=1
        for_order.append((-u,int(j)))
    return [j for _,j in sorted(for_order)[:limit]]

def search(packet,data,ids,cache):
    entries,x=data
    log=[]
    p=packet["test"]
    files=packet["source"]
    controls=packet["controls"]
    suite=[p]+[c["test"]for c in controls]
    for j in range(0,len(ids),12):
        batch=ids[j:j+12]
        pending=[i for i in batch if i not in cache]
        for i,v in zip(pending,outcomes(files,[p],[entries[k]for k in pending])):
            cache[i]=v[0]if v else None
        for i in batch:
            ok=judge(p,cache[i])=="pass"
            log.append(dict(index=i,public=ok,ran=bool(normalize(cache[i]))))
            if not ok:continue
            item=entries[i]
            outcome=outcomes(files,suite,[item])[0]
            if not outcome or judge(p,outcome[0])!="pass":continue
            broken=sum(normalize(o)!=c["observed"]for o,c in zip(outcome[1:],controls))
            log[-1]["broken"]=broken
            if broken==0 and len(outcome)==len(suite):
                return dict(edit=item["edit"],op=item["op"],log=log,charged=j+len(batch))
    return dict(edit=None,log=log,charged=len(ids))
