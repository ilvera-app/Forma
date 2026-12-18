"""Independent grader diagnostics. Never provide any later assertion to the solver."""
from .inquest_coverage import *
from discovery.repo_context import context
from intent_core.readout import arrange,repository
from intent_core.guest import validate
from intent_core.algebra import make,semantic
import ast,copy
def exceptions(files,paths):
    idx=repository(files)
    for path in paths:
        if path not in files or "test"not in path.lower():continue
        try:tree=ast.parse(files[path])
        except Exception:continue
        top=[n for n in tree.body if isinstance(n,(ast.Import,ast.ImportFrom,ast.Assign))]
        for f in ast.walk(tree):
            if not isinstance(f,ast.FunctionDef)or not f.name.startswith("test"):continue
            if any(isinstance(v,ast.Call)and getattr(v.func,"attr","")in ("skip","skipif","xfail")for v in f.decorator_list):continue
            contexts=[{}]
            for d in f.decorator_list:
                if isinstance(d,ast.Call)and getattr(d.func,"attr","")=="parametrize"and len(d.args)>=2:
                    try:
                        keys=ast.literal_eval(d.args[0])
                        if isinstance(keys,str):keys=keys.replace(" ","").split(",")
                        options=ast.literal_eval(d.args[1])
                        contexts=[{**a,**dict(zip(keys,[v]if len(keys)==1 else v,strict=True))}
                                for a in contexts for v in options][:80]
                    except Exception:contexts=[]
            for params in contexts:
                st=top+[ast.parse(k+"="+repr(v)).body[0]for k,v in params.items()if k.isidentifier()]
                for n in f.body:
                    if isinstance(n,(ast.Import,ast.ImportFrom,ast.Assign,ast.AnnAssign,ast.Expr)):st.append(n)
                    elif isinstance(n,ast.With)and len(n.items)==len(n.body)==1:
                        c=n.items[0].context_expr
                        if not isinstance(c,ast.Call)or getattr(c.func,"attr","")not in ("raises","assertRaises")or len(c.args)!=1 or c.keywords:continue
                        if not isinstance(c.args[0],(ast.Name,ast.Attribute))or not isinstance(n.body[0],ast.Expr):continue
                        expr=n.body[0].value
                        try:
                            p=make(arrange(st,expr,idx),ast.unparse(expr),"raises",ast.unparse(c.args[0]).split(".")[-1],0,90,"maintainer exception")
                            validate(p["setup"],p["expr"],idx[0])
                            yield p
                        except Exception:pass
def audit(item):
    warnings.simplefilter("ignore")
    name,i=item
    meta=read(P/(PANELS[name]+"owner.json"))[i]
    before=project(meta)
    after=snapshot(meta["repo"],meta["fixed"])
    paths=sorted(k for k in set(before)|set(after)if before.get(k)!=after.get(k))
    seen=set()
    suite=[]
    err=False
    def plans(files):
        yield from expanded(files,paths)
        yield from exceptions(files,paths)
    try:
        seen.update((q["setup"],q["expr"])for q in plans(before))
        for q in plans(after):
            tag=(q["setup"],q["expr"])
            if tag in seen:continue
            seen.add(tag)
            suite.append(q)
    except Exception:err=True
    touched=lambda r:r and any(k in paths for k,n in r["hit"])
    matched=0
    with context():
        for j in range(0,len(suite),20):
            part=suite[j:j+20]
            for q,a,b in zip(part,batch(before,part),batch(after,part),strict=True):
                if judge(q,a)=="fail"and judge(q,b)=="pass"and touched(a)and touched(b):matched+=1
    return dict(i=i,extracted=len(suite),matched=matched,error=err)
if __name__=="__main__":
    require(design()==read(ROOT/"v2-lock.json")["protocol"],"lock")
    for name,prefix in PANELS.items():
        n=read(D/(prefix+"cases.json"))["n"]
        with ProcessPoolExecutor(3)as pool:rows=list(pool.map(audit,[(name,i)for i in range(n)]))
        out={k:sum(bool(v[k])for v in rows)for k in ["extracted","matched","error"]}
        print(name,out)
        seal(ROOT/f"expanded-{name}.json",dict(rows=rows,totals=out))
