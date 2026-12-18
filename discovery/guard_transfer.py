"""Induce candidate preconditions from homologous functions on the parent tree."""
from collections import defaultdict
from .field_think import outcomes,normalize,judge
from .field_edits import offsets,bounds
from intent_core.project import modules
import ast,copy,builtins,re
def schemas(files,lines):
    trace=defaultdict(set)
    for path,line in lines:trace[path].add(line)
    candidates=defaultdict(list)
    targets=[]
    for path,_ in modules(files).values():
        try:tree=ast.parse(files[path])
        except (ValueError,SyntaxError):continue
        for f in ast.walk(tree):
            if not isinstance(f,ast.FunctionDef)or not f.body:continue
            names=[a.arg for a in f.args.posonlyargs+f.args.args]
            signature=f.name,len(names)
            if path in trace and any(f.lineno<=k<=f.end_lineno for k in trace[path]):
                targets.append((path,f,names,signature))
            for stmt in f.body:
                if not isinstance(stmt,ast.If)or stmt.orelse or len(stmt.body)!=1:continue
                if not isinstance(stmt.body[0],(ast.Return,ast.Raise)):continue
                if any(isinstance(v,(ast.Yield,ast.YieldFrom,ast.Await,ast.NamedExpr))for v in ast.walk(stmt)):continue
                externals={v.id for v in ast.walk(stmt)if isinstance(v,ast.Name)}
                if externals-set(names)-set(vars(builtins)):continue
                if not externals.intersection(names):continue
                if len(ast.unparse(stmt))>240:continue
                for n in range(len(names)-len(f.args.defaults),len(names)+1):
                    if externals.intersection(names[n:]):continue
                    candidates[(f.name,n)].append((path,names[:n],stmt))
    ideas={}
    for path,f,names,signature in targets:
        body=f.body[int(ast.get_docstring(f)is not None):]
        if not body:continue
        src=files[path]
        loc=offsets(src)
        at=bounds(src,loc,body[0])[0]
        newline="\r\n"if "\r\n"in src else "\n"
        sep=newline+" "*body[0].col_offset
        for donor,args,stmt in candidates[signature]:
            if donor==path:continue
            bind=dict(zip(args,names))
            class Rename(ast.NodeTransformer):
                def visit_Name(self,n):
                    if n.id in bind:n.id=bind[n.id]
                    return n
            new=Rename().visit(copy.deepcopy(stmt))
            if any(ast.dump(s)==ast.dump(new)for s in body):continue
            text=ast.unparse(new).replace("\n",sep)+sep
            try:ast.parse(src[:at]+text+src[at:])
            except SyntaxError:continue
            edit=(path,at,at,text)
            ideas.setdefault(edit,set()).add(donor)
    return [dict(edit=list(e),donors=sorted(s),op="shared precondition")for e,s in sorted(ideas.items(),key=lambda z:(-len(z[1]),len(z[0][-1]),z[0]))]
def search(files,sample,lines):
    plans=[sample["test"]]+[q["test"]for q in sample["controls"]]
    ideas=schemas(files,lines)[:24]
    found=[]
    for j in range(0,len(ideas),6):
        group=ideas[j:j+6]
        for op,out in zip(group,outcomes(files,[plans[0]],group)):
            if not out or judge(plans[0],out[0])!="pass":continue
            if not normalize(out[0])or normalize(out[0])==sample["old"]:continue
            if plans[0]["op"]=="completes"and out[0].get("kind")=="NoneType":continue
            replay=outcomes(files,plans,[op])[0]
            if not replay or len(replay)!=len(plans)or normalize(replay[0])!=normalize(out[0]):continue
            if any((normalize(r)!=c["observed"]if c["origin"]=="project"else (normalize(r)or [])[:2]!=c["observed"][:2])for c,r in zip(sample["controls"],replay[1:])):continue
            found.append(op)
        if found:break
    return dict(n=len(ideas),proposal=found[0]if found else None)
