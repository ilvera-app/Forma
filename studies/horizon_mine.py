"""Static extraction from published tests. No imports from the projects."""
import ast,sys,re,doctest,warnings,random
from collections import Counter,defaultdict
from .horizon_sources import ROOT,OUT,files
from forma.paths import *
from forma import concepts as c

SKIP=(ValueError,TypeError,SyntaxError,KeyError,IndexError,AttributeError,OverflowError,RecursionError)
def simple(x):
    v=c.value(x)
    require(len(canonical(v))<=1200 and (type(v) not in (str,list) or len(v)<=128),"Large")
    return v


def name(n):
    if isinstance(n,ast.Name):return n.id
    if isinstance(n,ast.Attribute) and isinstance(n.value,ast.Name):return n.attr
    return ""


def lit(n,bindings):
    if isinstance(n,ast.Name):return bindings[n.id]
    return ast.literal_eval(n)


def bindings(f):
    for d in f.decorator_list:
        if isinstance(d,ast.Call) and ast.unparse(d.func).endswith(".parametrize"):
            try:
                fields=ast.literal_eval(d.args[0])
                if isinstance(fields,str):fields=[v.strip()for v in fields.split(",")]
                if not all(type(v)is str for v in fields):continue
                for item in d.args[1].elts:
                    try:
                        if isinstance(item,ast.Call)and ast.unparse(item.func).endswith(".param"):data=[ast.literal_eval(v) for v in item.args]
                        else:
                            data=ast.literal_eval(item)
                            if len(fields)==1:data=[data]
                        yield dict(zip(fields,data,strict=True))
                    except SKIP:pass
            except SKIP:pass
    yield {}


def extract(package,group):
    defs=defaultdict(list)
    cases=defaultdict(dict)
    broken=set()
    tests=[]
    def add(call,expected,binding,source):
        if not isinstance(call,ast.Call)or call.keywords:return
        target=name(call.func)
        if len(defs[target])!=1:return
        try:
            x=[simple(lit(a,binding)) for a in call.args]
            y=simple(lit(expected,binding))
            if not 1<=len(x)<=4:return
            ref=target,len(x)
            h=key(x)
            if h in cases[ref] and not c.same(cases[ref][h][1],y):broken.add(ref)
            cases[ref][h]=(x,y,source)
        except SKIP:pass
    for p,body in files(group,package):
        try:t=ast.parse(body)
        except SKIP:continue
        rel=p.split("/",1)[-1]
        if "test" in rel.lower():
            tests.extend((p,f) for f in ast.walk(t) if isinstance(f,ast.FunctionDef)and f.name.startswith("test"))
        elif not any(w in rel.split("/")for w in ("build","docs","examples","benchmarks")):
            for n in t.body:
                if isinstance(n,ast.FunctionDef)and not n.name.startswith("_"):
                    defs[n.name].append((p,n))
    for k in list(defs):
        if len(defs[k])!=1:continue
        p,f=defs[k][0]
        try:
            for ex in doctest.DocTestParser().get_examples(ast.get_docstring(f)or ""):
                try:
                    expr=ast.parse(ex.source.strip(),mode="eval").body
                    expected=ast.parse(ex.want.strip(),mode="eval").body
                    if isinstance(expr,ast.Call)and name(expr.func)==k:add(expr,expected,{},[p,"doc",ex.lineno])
                except SKIP:pass
        except SKIP:pass
    for p,f in tests:
        for node in ast.walk(f):
            left=right=None
            if isinstance(node,ast.Assert):
                e=node.test
                if isinstance(e,ast.Compare)and len(e.ops)==1 and isinstance(e.ops[0],(ast.Eq,ast.Is)):
                    left,right=e.left,e.comparators[0]
                    if isinstance(right,ast.Call) and not isinstance(left,ast.Call):left,right=right,left
            elif isinstance(node,ast.Expr)and isinstance(node.value,ast.Call):
                e=node.value
                if name(e.func) in ("assertEqual","assertListEqual","assertEquals")and len(e.args)==2:
                    left,right=e.args
                    if isinstance(right,ast.Call)and not isinstance(left,ast.Call):left,right=right,left
            if isinstance(left,ast.Call)and name(left.func) in defs:
                for m in bindings(f):add(left,right,m,[p,"assert",node.lineno])
    tasks=[]
    for ref,items in cases.items():
        keyname,d=ref
        p,f=defs[keyname][0]
        text=ast.get_docstring(f)or ""
        request=re.split(r">>>|\n\s*\n|:param|Examples?:",text,1)[0].strip()[:500]
        rows=list(items.values())
        if ref in broken or not rows:continue
        if not all(len({type(row[0][j]) for row in rows})==1 for j in range(d)):continue
        if len({type(y)for x,y,s in rows})!=1:continue
        if any(isinstance(v,list) and any(isinstance(w,list) for w in v)for x,y,s in rows for v in x+[y]):continue
        if not len(f.args.posonlyargs+f.args.args)>=d and not f.args.vararg:continue
        ident=key([package,p,keyname,d])
        random.Random(int(ident[:12],16)).shuffle(rows)
        tasks.append(dict(id=ident,package=package,file=p,name=keyname,brief=request,
             signature=[a.arg for a in f.args.posonlyargs+f.args.args],rows=rows[:128]))
    return tasks


def gather(group):
    warnings.simplefilter("ignore")
    info=read(ROOT/group/"sources.json")
    tasks=[]
    failed={}
    for pkg,meta in info.items():
        if "error" in meta:continue
        try:tasks+=extract(pkg,group)
        except Exception as e:failed[pkg]=str(e)[:100]
    seen=set()
    fresh=[]
    for task in tasks:
        sig=key(sorted(key([x,y]) for x,y,_ in task["rows"]))
        if sig in seen:continue
        seen.add(sig)
        fresh.append(task)
    print(group,len(fresh),Counter(min(6,len(r["rows"]))for r in fresh),len(set(r['package']for r in fresh)),failed)
    seal(ROOT/group/"tasks.json",dict(tasks=fresh,failures=failed,script=sha(__file__),source=sha(ROOT/group/"sources.json")))


if __name__=="__main__":gather(sys.argv[1])
