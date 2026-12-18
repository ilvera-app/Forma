"""Learn a conditional repair from observable consequences of local interventions.
Only parent-side executable documentation may act as a training specification."""
import ast,copy,itertools,re,json,functools,random
from .joint_guest import restricted
from .field_lab import bundle
from .field_edits import bounds,offsets
from intent_core.guest import PROGRAM
from forma.paths import canonical,require

def specification(text,line,expr):
    node=next(n for n in ast.walk(ast.parse(text))if isinstance(n,ast.FunctionDef)and n.lineno<=line<=n.end_lineno)
    doc=ast.get_docstring(node)or ""
    found=re.search(r"(?is)\bequivalent to\s+[\x60]{2}(.+?)[\x60]{2}",doc)
    require(found is not None,"no executable contract")
    ref=ast.unparse(ast.parse(found[1],mode="eval"))
    args=[a.arg for a in node.args.args]
    call=ast.parse(expr,mode="eval").body
    require(isinstance(call,ast.Call)and len(call.args)==len(args) and not call.keywords,"positional contract")
    return node,ref,args,[ast.literal_eval(a)for a in call.args]

def perturb(example):
    axes=[]
    for a in example:
        if type(a)is int:
            axis=list(dict.fromkeys([a,-1,0,1,2]))
        elif isinstance(a,(str,list,tuple)):
            axis=[a[:i]for i in range(min(3,len(a))+1)]
        else:axis=[a]
        axes.append(axis)
    return list(itertools.islice(itertools.product(*axes),192))

HARNESS=r'''
import traceback
namespace=vars(__import__(MODULE,fromlist=["*"]))
entry=namespace[ENTRY]
import itertools,math,operator
scope={k:v for m in (itertools,math,operator) for k,v in vars(m).items() if not k.startswith("_")}
scope.update(namespace)
ref=eval("lambda "+",".join(ARGS)+": "+REFERENCE,scope)
def observed(fn,args):
    try:
        v=fn(*args)
        return ["value",type(v).__name__,repr(v)[:4096]]
    except Exception as e:
        return ["error",type(e).__name__]
def local(scope,default):
    global mark
    mark={k:bool(v) for k,v in scope.items() if not k.startswith("_") and type(v) in (str,int,float,list,tuple,bool,dict)}
    if choice is None:return default()
    return choice
namespace["_forma_intervene"]=local
out=[]
for row in INPUTS:
    mark=None
    choice=None
    want=observed(ref,row)
    if want[0]=="error"and want[1]in ("NameError","ImportError","AttributeError"):raise ValueError("unresolved documentation")
    got=observed(entry,row)
    if MODE=="review":
        out.append([got==want,want[0]])
    elif MODE=="locate":
        if got==want:continue
        try:entry(*row)
        except Exception as err:
            out.extend(x.lineno for x in traceback.extract_tb(err.__traceback__) if x.name==ENTRY)
    elif mark is not None:
        good=[0]if got==want else []
        if not good:
            for j,choice in enumerate(VALUES,1):
                if observed(entry,row)==want:good.append(j)
        out.append([mark,good])
print("FINDINGS"+json.dumps(out))
'''
def experiment(files,path,node,ref,args,inputs,mode,values=()):
    from intent_core.project import modules
    mod=next(k for k,(p,_)in modules(files).items()if p==path)
    sources=bundle(files,{mod.split(".")[0]})
    prelude=PROGRAM.split("def profile(")[0].replace("PAYLOAD",repr(canonical([sources,[]]).decode()))
    params=dict(MODULE=mod,ENTRY=node.name,ARGS=args,REFERENCE=ref,INPUTS=inputs,VALUES=values,MODE=mode)
    out=restricted(prelude+"\n"+"".join(k+"="+repr(v)+"\n"for k,v in params.items())+HARNESS)
    require(out is not None and b"FINDINGS"in out,"guest unavailable")
    return json.loads(out.split(b"FINDINGS")[-1])

def tree(evidence,expressions,depth=3):
    """Minimum branching expression satisfying every allowed outcome set."""
    if not evidence:return None
    names=set.intersection(*(set(d)for d,_ in evidence))
    @functools.lru_cache(None)
    def fit(ids,left):
        ok=set.intersection(*(set(evidence[i][1])for i in ids))
        if ok:return (0,expressions[min(ok)])
        if not left:return None
        options=[]
        for name in sorted(names):
            yes=tuple(i for i in ids if evidence[i][0][name])
            no=tuple(i for i in ids if not evidence[i][0][name])
            if not yes or not no:continue
            a,b=fit(yes,left-1),fit(no,left-1)
            if a and b:options.append((a[0]+b[0]+1,f"({a[1]} if {name} else {b[1]})"))
        if options:return min(options,key=lambda pair:(pair[0],len(pair[1]),pair[1]))
    return fit(tuple(range(len(evidence))),depth)
def improve(files,edit,expr):
    path,lo,hi,replacement=edit
    parent=files[path]
    src=parent[:lo]+replacement+parent[hi:]
    node,ref,args,sample=specification(src,src.count("\n",0,lo)+1,expr)
    generated=perturb(sample)
    source=files|{path:src}
    at=set(experiment(source,path,node,ref,args,generated,"locate"))
    constants=sorted({n.value for n in ast.walk(node)if isinstance(n,ast.Constant)and type(n.value)is int and abs(n.value)<=8})
    for n in ast.walk(node):
        if not isinstance(n,ast.Assign)or n.lineno not in at:continue
        l,h=bounds(src,offsets(src),n.value)
        original=src[l:h]
        altered=src[:l]+"_forma_intervene(locals(), lambda: "+original+")"+src[h:]
        evidence=experiment(files|{path:altered},path,node,ref,args,generated,"force",constants)
        rule=tree(evidence,[original]+list(map(str,constants)))
        if not rule or not rule[0]:continue
        patch=src[:l]+rule[1]+src[h:]
        check=experiment(files|{path:patch},path,node,ref,args,generated,"review")
        if all(ok for ok,_ in check):
            return dict(start=l,end=h,expression=rule[1],decisions=rule[0],trials=len(generated),observations=len(evidence),
                        changed=sum(0 not in ok for _,ok in evidence),document=ref,inputs=generated)
    return None
