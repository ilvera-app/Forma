"""Independent completion cases from real library routines. Measure originals only in CPython/WASI."""
import ast,sys,random,warnings,builtins,math
from collections import Counter
from forma import lab
from forma.paths import *
from .horizon_sources import ROOT,OUT,files
SAFE=(TypeError,ValueError,ArithmeticError,AttributeError,RecursionError,SyntaxError,KeyError,IndexError)
def values(sig,d):
    rng=random.Random(int(sig[:12],16))
    menus=[[-4,-2,-1,0,1,2,3,4,5,7,10,12,17,30,31,42],
          [-1.5,-.5,.1,.25,.5,1.1,1.9,2.1,2.5,4.0,12.5,19.1],
          ["","0","12","1","any","ABC"," AbcD ","word_pair","hello-there","0.25","a b c","  a   b","x/y","X..Z","k=3","a,b","é","aabbcc"],
          [[],[1],[2,3],[-1,0,2],[8,1,8,2],["a","b"],["one","two","one"],[4,3,2,1],[-5,2,4,7,8],[0,0],[1,1,2]]]
    result=[]
    for menu in menus:
        for i,v in enumerate(menu):
            others=rng.choices(menu,k=d-1)
            if d>1 and i%3==0:others=rng.choices(menus[0][3:10],k=d-1)
            result.append([v,*others])
    rng.shuffle(result)
    return result


def holes(tree):
    for n in ast.walk(tree):
        if isinstance(n,ast.BinOp):yield n,'binary'
        if isinstance(n,ast.UnaryOp):yield n,'unary'
        if isinstance(n,ast.Compare)and len(n.ops)==1:yield n,'compare'
        if isinstance(n,ast.Call):
            if isinstance(n.func,ast.Name):yield n,'call'
            if isinstance(n.func,ast.Attribute):yield n,'method'


def source(f):
    d=len(f.args.posonlyargs)+len(f.args.args)
    if not 1<=d<=4 or f.args.kwonlyargs or f.decorator_list or f.args.vararg or f.args.kwarg:return
    if f.name.startswith(("test","__")):return
    doc=ast.get_docstring(f)or ""
    if doc:f.body=f.body[1:]
    if not f.body:return
    f.returns=None
    for a in f.args.posonlyargs+f.args.args:a.annotation=None
    f.args.defaults=[]
    nodes=list(ast.walk(f))
    if len(nodes)>125 or len(nodes)<9 or not any(isinstance(n,ast.Return)for n in nodes):return
    if any(isinstance(n,(ast.While,ast.Import,ast.ImportFrom,ast.Yield,ast.YieldFrom,ast.Raise,ast.Assert,ast.Try,ast.Lambda))for n in nodes):return
    names={n.id for n in nodes if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Load)}
    local={n.id for n in nodes if isinstance(n,ast.Name)and isinstance(n.ctx,ast.Store)}|{n.arg for n in nodes if isinstance(n,ast.arg)}
    free=names-local
    if free-set(dir(builtins))-{"math","string","itertools","collections","statistics","operator","functools","bisect"}:return
    if free.intersection({"help","breakpoint","input","print","globals","locals","exit","quit","open","eval","exec","compile","vars","dir","type"}):return
    extras=sorted(free & lab.LIBRARIES)
    text=("import "+", ".join(extras)+"\n" if extras else "")+ast.unparse(f)
    lab.limits(text,f.name)
    tree=ast.parse(text)
    candidates=list(holes(tree))
    if not candidates:return
    sig=key(ast.dump(f))
    idx=int(sig[:8],16)%len(candidates)
    n,kind=candidates[idx]
    if kind=="compare":n.ops=[ast.Eq()]
    if kind=="binary":n.op=ast.Add()
    if kind=="unary":n.op=ast.UAdd()
    if kind=="call":n.func.id="MISSING_OPERATION"
    if kind=="method":n.func.attr="MISSING_OPERATION"
    return dict(raw=text,name=f.name,d=d,brief=doc.split("\n\n")[0][:400],hole=idx,kind=kind,
                masked=ast.unparse(tree),id=sig)


def collect(group,j):
    warnings.simplefilter("ignore")
    info=read(ROOT/group/"sources.json")
    data=[]
    counts=Counter()
    for pos,(pkg,meta)in enumerate(info.items()):
        if pos%4!=j or "error"in meta:continue
        one=[]
        for path,body in files(group,pkg):
            if any(w in path.lower().split("/",1)[-1] for w in ("test","example","/doc/","setup.py")):continue
            try:t=ast.parse(body)
            except SAFE:continue
            for f in t.body:
                if isinstance(f,ast.FunctionDef):
                    counts["functions"]+=1
                    try:v=source(f)
                    except SAFE:continue
                    if v:one.append(dict(v,package=pkg,file=path))
        counts["eligible"]+=len(one)
        data+=sorted(one,key=lambda x:x["id"])[:160]
    candidates=list({v["id"]:v for v in data}.values())
    print(j,counts,len(candidates),flush=True)
    valid=[]
    for i in range(0,len(candidates),32):
        group_rows=candidates[i:i+32]
        calls=[(r["raw"],r["name"],values(r["id"],r["d"]))for r in group_rows]
        replies,stats=lab.group(calls,size=12)
        for t,reply in zip(group_rows,replies):
            examples={key(x):[x,y["value"]]for x,y in zip(reply.calls,reply.results)if y["ran"]
                and len(canonical(y["value"]))<1200}
            if len(examples)<8 or len({key(y)for x,y in examples.values()})<2:continue
            valid.append(dict(t,rows=list(examples.values())))
    seal(ROOT/group/f"measured{j}.json",dict(candidates=counts,tasks=valid,source=sha(__file__)))
    print("valid",len(valid),flush=True)


def combine(group):
    stats=Counter()
    seen=set()
    tasks=[]
    for i in range(4):
        packet=read(ROOT/group/f"measured{i}.json")
        require(packet['source']==sha(__file__),"Changed selection")
        stats.update(packet["candidates"])
        for t in packet["tasks"]:
            if t["id"] in seen:continue
            seen.add(t["id"])
            tasks.append(t)
    random.Random(8391402).shuffle(tasks)
    print(group,len(tasks),len({r['package']for r in tasks}),Counter(r["kind"]for r in tasks))
    seal(ROOT/group/"completion.json",dict(stats=stats,tasks=tasks,source=sha(__file__)))


if __name__=="__main__":
    group,b=sys.argv[1:3]
    if b=="grade":combine(group)
    else:collect(group,int(b))
