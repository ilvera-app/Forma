"""Recognize bounded, immutable, table-driven unittest cases. No execution of test modules."""
import ast
from .relations import extract, resolve, evaluate
from forma.paths import key,require
from forma.contracts import compare


def scalar(expr,env):
    if isinstance(expr,ast.Name):return env[expr.id]
    v=ast.literal_eval(expr)
    require(v is None or type(v)in (str,bool,float,int),"Not a scalar")
    return v


def table_calls(source,law):
    tree=ast.parse(source)
    aliases=[q for stmt in tree.body if isinstance(stmt,ast.ImportFrom)and stmt.module==law.module and not stmt.level
             for q in stmt.names if q.name==law.name and not q.asname]
    if len(aliases)!=1:return
    if any((isinstance(n,ast.Name)and isinstance(n.ctx,ast.Store)and n.id==law.name)
           or (isinstance(n,ast.arg)and n.arg==law.name)
           or isinstance(n,ast.alias)and (n.name=="*"or n.asname==law.name or (n.name==law.name and n is not aliases[0]))
           or isinstance(n,(ast.ClassDef,ast.AsyncFunctionDef,ast.FunctionDef))and n.name==law.name for n in ast.walk(tree)):return
    fns=[fn for top in tree.body for fn in (top.body if isinstance(top,ast.ClassDef)else [top])
         if isinstance(fn,ast.FunctionDef)and fn.name.startswith("test")and not fn.decorator_list]
    for fn in fns:
        body=fn.body[1:]if ast.get_docstring(fn)is not None else fn.body
        if not body or len(body)>2 or not isinstance(body[-1],ast.For):continue
        loop=body[-1]
        if loop.orelse or len(loop.body)!=1 or not isinstance(loop.target,(ast.List,ast.Tuple)):continue
        if not all(isinstance(t,ast.Name)for t in loop.target.elts):continue
        names=[t.id for t in loop.target.elts]
        if len(set(names))!=len(names):continue
        stmt=loop.body[0]
        if isinstance(stmt,ast.With):
            if len(stmt.items)!=1 or len(stmt.body)!=1 or stmt.items[0].optional_vars:continue
            call=stmt.items[0].context_expr
            if not isinstance(call,ast.Call)or ast.unparse(call.func)!="self.subTest":continue
            if any(not isinstance(n,(ast.Name,ast.Constant))for n in call.args+[k.value for k in call.keywords]):continue
            stmt=stmt.body[0]
        match=compare(stmt)
        if not match:continue
        call,y,kind=match
        if not isinstance(call.func,ast.Name)or call.func.id!=law.name or len(call.args)!=1 or call.keywords:continue
        seq=loop.iter
        if len(body)==2:
            a=body[0]
            if not isinstance(a,ast.Assign)or len(a.targets)!=1 or not isinstance(a.targets[0],ast.Name):continue
            if not isinstance(seq,ast.Name)or a.targets[0].id!=seq.id:continue
            seq=a.value
        if not isinstance(seq,(ast.List,ast.Tuple))or len(seq.elts)>128:continue
        try:
            samples=[]
            for row in seq.elts:
                if not isinstance(row,(ast.List,ast.Tuple)):raise ValueError()
                env=dict(zip(names,[scalar(v,{})for v in row.elts],strict=True))
                x=scalar(call.args[0],env)
                expected=scalar(y,env)
                if type(x)!=type(law.seed)or type(expected)!=type(law.wanted):raise ValueError()
                samples.append(dict(x=x,y=expected,line=row.lineno,assertion=stmt.lineno,owner=fn.name))
            yield from samples
        except (ValueError,TypeError,SyntaxError,KeyError,RecursionError):continue


def replay(text,read_file,tests,candidate):
    law,=extract(text)
    path,source,fn=resolve(law,read_file)
    samples=[]
    for name,body in tests:
        if law.name not in body:continue
        try:
            samples.extend(dict(r,path=name,origin=key(body))for r in table_calls(body,law))
        except (RecursionError,SyntaxError):continue
    require(0<len(samples)<=512,"No supported regression set")
    outputs=evaluate([ast.unparse(fn),candidate],law.name,[q["x"]for q in samples])
    gold=[q["y"]for q in samples]
    return dict(count=len(samples),base=outputs[0]==gold,preview=outputs[1]==gold,rows=samples,
                status="regression"if outputs[1]!=gold else "preserved observed examples")
