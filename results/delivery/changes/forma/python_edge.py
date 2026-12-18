"""Syntax is an interface. No import or evaluation of inspected Python in the host."""
from __future__ import annotations

import ast
import keyword
import math
import re
from dataclasses import dataclass

from .concepts import OPS, Term, arg, literal, kind, value, Outside
from .paths import require, key
from .project import parse_python

INFIX = {
    "combine":"+","difference":"-","append":"+","product":"*","ratio":"/","power":"**",
    "xor":"^","intersect_bits":"&","union_bits":"|",
    "quotient":"//","remainder":"%","equal":"==","different":"!=",
    "below":"<","above":">","at_most":"<=","at_least":">=","both":"&","either":"|",
}
CALL = {"extent":"len","magnitude":"abs","order":"sorted","total":"sum","least":"min",
        "greatest":"max","smaller":"min","larger":"max","some":"any","every":"all","string":"str"}
METHOD = {"upper":"upper","lower":"lower","fields":"split","trim":"strip","begins":"startswith",
          "ends":"endswith","count":"count","join":"join"}
OPERATOR = {ast.Add:"combine",ast.Sub:"difference",ast.Mult:"product",ast.Div:"ratio",ast.FloorDiv:"quotient",
            ast.Mod:"remainder",ast.BitAnd:"both",ast.BitOr:"either",
            ast.Eq:"equal",ast.NotEq:"different",ast.Lt:"below",ast.Gt:"above",ast.LtE:"at_most",ast.GtE:"at_least"}


def identifier(name):
    return isinstance(name,str) and bool(re.fullmatch(r"[a-zA-Z_]\w{0,95}",name,re.ASCII)) and not keyword.iskeyword(name)


def render(t, names, pretty=False):
    if t.name in {"map_each","keep_each"}:
        loop="item"
        while loop in names:
            loop="_"+loop
        seq=render(t.args[0],names)
        extended=tuple(names[:14])+(None,)*max(0,14-len(names))+(loop,)
        effect=render(t.args[1],extended)
        if t.name=="keep_each":
            return f"[{loop} for {loop} in {seq} if {effect}]"
        return f"[{effect} for {loop} in {seq}]"
    if t.name=="input":
        return names[t.atom]
    if t.name=="literal":
        v=repr(t.atom)
        return f"({v})" if v.startswith("-") else v
    vals=[render(k,names)for k in t.args]
    n=t.name
    a=vals[0]
    if n=="interface":
        from .interface import operation
        return operation(t.atom,len(vals)).format(vals)
    if n=="indexes":
        return f"list(range({a}))"
    if n=="unique":
        return f"list(dict.fromkeys({a}))"
    if n=="integer":
        return f"int({a})"
    if n in INFIX:
        return f"({a} {INFIX[n]} {vals[1]})"
    if n in CALL:
        return CALL[n]+"("+", ".join(vals)+")"
    if n in METHOD:
        return f"({a}).{METHOD[n]}("+", ".join(vals[1:])+")"
    if n=="negate":
        return f"(-{a})"
    if n=="invert":
        return f"(not {a})"
    if n=="choose":
        return f"({vals[1]} if {a} else {vals[2]})"
    if n=="reverse":
        return f"({a})[::-1]"
    if n=="contains":
        return f"({vals[1]} in {a})"
    if n in {"prefix","suffix","item"}:
        where = {"prefix":":"+vals[1],"suffix":vals[1]+":","item":vals[1]}[n]
        return f"({a})[{where}]"
    raise Outside("Missing renderer")


def needs_binding(t):
    """The compact parser cannot recover these operations from printed syntax.
    A checked AST match is required before using the emitted relation instead.
    """
    from .concepts import EXTENDED
    return any(q.name in EXTENDED or q.name in ("interface","history","accumulate","from_first")
               for q in t.parts())


def used_builtins(t):
    result={CALL[a.name]for a in t.parts() if a.name in CALL}
    if any(v.name in ("history","accumulate","from_first")for v in t.parts()):
        from .loop import RESERVED
        result.update(RESERVED)
    for a in t.parts():
        if a.name=="interface":
            from .interface import operation
            result.update(operation(a.atom,len(a.args)).builtins)
        result.update({"indexes":("list","range"),"unique":("list","dict"),
                       "integer":("int",)}.get(a.name,()))
    return result


def definition(name,names,t):
    require(identifier(name) and all(identifier(s) for s in names) and len(names)==len(set(names)),
            "Invalid signature")
    used=used_builtins(t)
    require(not used.intersection({*names,name}),"Shadowed built-in")
    require(t.uses.issubset(range(len(names))) and t.size<=128 and t.depth<24,"Invalid body")
    if any(v.name in ("history","accumulate","from_first")for v in t.parts()):
        from .loop import body
        code=body(name,names,t)
        return f"def {name}({', '.join(names)}):\n"+"".join("    "+s+"\n"for s in code)
    return f"def {name}({', '.join(names)}):\n    return {render(t,names)}\n"


def _lower(x, env, depth=0, resolve=None):
    if depth>20:
        raise Outside("Expression too long")
    def child(v):
        return _lower(v,env,depth+1,resolve)
    if isinstance(x,ast.Name) and x.id in env:
        return env[x.id]
    if isinstance(x,ast.Constant) and type(x.value) in {int,float,bool,str}:
        return literal(x.value)
    if isinstance(x,ast.UnaryOp):
        if isinstance(x.op,ast.USub):
            a=child(x.operand)
            if a.name=="literal" and type(a.atom) in (int,float):
                return literal(-a.atom)
            return Term("negate",(a,))
        if isinstance(x.op,ast.Not):
            return Term("invert",(child(x.operand),))
    if isinstance(x,ast.BinOp) and type(x.op) in OPERATOR:
        return Term(OPERATOR[type(x.op)],(child(x.left),child(x.right)))
    if isinstance(x,ast.Compare) and len(x.ops)==1:
        test=type(x.ops[0])
        if test in OPERATOR:
            return Term(OPERATOR[test],(child(x.left),child(x.comparators[0])))
        if test==ast.In:
            return Term("contains",(child(x.comparators[0]),child(x.left)))
    if isinstance(x,ast.IfExp):
        return Term("choose",(child(x.test),child(x.body),child(x.orelse)))
    if isinstance(x,ast.Subscript):
        q=x.slice
        a=child(x.value)
        if isinstance(q,ast.Slice):
            if q.lower is None and q.upper is None and q.step and ast.dump(q.step)=="UnaryOp(op=USub(), operand=Constant(value=1))":
                return Term("reverse",(a,))
            if q.step is None and (q.lower is None)!=(q.upper is None):
                return Term("prefix" if q.lower is None else "suffix",(a,child(q.lower or q.upper)))
        else:
            return Term("item",(a,child(q)))
    if isinstance(x,ast.Call) and not x.keywords:
        if resolve is not None and isinstance(x.func,ast.Name) and x.func.id not in env:
            branch=resolve(x.func.id)
            if branch is not None:
                body,arity=branch
                if len(x.args)!=arity:
                    raise Outside("Mismatched call arity")
                result=body.substitute([child(v) for v in x.args])
                if result.depth>20 or result.size>120:
                    raise Outside("Large call composition")
                return result
        if isinstance(x.func,ast.Name) and x.func.id not in env:
            for n,func in CALL.items():
                if func==x.func.id and len(x.args)==OPS[n].arity:
                    return Term(n,tuple(map(child,x.args)))
        if isinstance(x.func,ast.Attribute):
            for n,func in METHOD.items():
                if x.func.attr==func and len(x.args)+1==OPS[n].arity:
                    return Term(n,(child(x.func.value),*map(child,x.args)))
    raise Outside("Unmodelled operation")


def _block(statements, env, resolve=None):
    env=env.copy()
    for i,stmt in enumerate(statements):
        if i==0 and isinstance(stmt,ast.Expr) and isinstance(stmt.value,ast.Constant) and type(stmt.value.value) is str:
            continue
        if isinstance(stmt,ast.Return):
            return _lower(stmt.value,env,resolve=resolve)
        if isinstance(stmt,ast.Assign) and len(stmt.targets)==1 and isinstance(stmt.targets[0],ast.Name):
            v=_lower(stmt.value,env,resolve=resolve)
            if v.size>48:
                raise Outside("Large subexpression")
            env[stmt.targets[0].id]=v
        elif isinstance(stmt,ast.If) and len(stmt.body)==1 and isinstance(stmt.body[0],ast.Return):
            return Term("choose",(_lower(stmt.test,env,resolve=resolve),_block(stmt.body,env,resolve),
                                  _block(stmt.orelse+statements[i+1:],env,resolve)))
        else:
            raise Outside("Body is not a pure expression")
    raise Outside("No return")


@dataclass(frozen=True)
class Function:
    name: str
    parameters: tuple
    term: Term | None
    line: int
    end: int
    doc: str | None
    declaration: str


def functions(text):
    tree=parse_python(text)
    if not tree:
        return
    names=[s.name for s in tree.body if isinstance(s,(ast.FunctionDef,ast.AsyncFunctionDef))]
    lines=text.splitlines()
    for s in tree.body:
        if not isinstance(s,ast.FunctionDef) or s.decorator_list or names.count(s.name)!=1:
            continue
        a=s.args
        if a.vararg or a.kwarg or a.kwonlyargs or a.posonlyargs or a.defaults or not identifier(s.name):
            continue
        params=tuple(t.arg for t in a.args)
        if not (0<len(params)<=12 and all(map(identifier,params))):
            continue
        env={p:arg(j)for j,p in enumerate(params)}
        try:
            t=_block(s.body,env)
            if t.size>80 or t.depth>18:
                t=None
        except (Outside,ValueError,TypeError,KeyError,RecursionError):
            t=None
        yield Function(s.name,params,t,s.lineno,s.end_lineno,ast.get_docstring(s,clean=False),
                       "\n".join(lines[s.lineno-1:s.end_lineno]))


def replace(text, original, term):
    """Preserve the header, usage contract, comments outside the replaced body and other bytes."""
    fresh={f.name:f for f in functions(text)}
    require(original.name in fresh and original==fresh[original.name],"Definition changed")
    definition(original.name,original.parameters,term)
    tree=parse_python(text)
    node=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.lineno==original.line)
    require(not getattr(node,"type_params",None),"Unsupported generic signature")
    body=node.body
    if original.doc is not None:
        body=body[1:]
    require(body, "Docstring only")
    used=used_builtins(term)
    if used:
        for x in tree.body:
            bound={v.id for v in ast.walk(x) if isinstance(v,ast.Name) and isinstance(v.ctx,ast.Store)}
            if isinstance(x,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)):
                bound={x.name}
            if isinstance(x,(ast.Import,ast.ImportFrom)):
                bound.update(v.asname or v.name.split(".")[0] for v in x.names)
            require(not (used & bound or "*" in bound),"Module may shadow a builtin")
    lines=text.splitlines(keepends=True)
    first,last=body[0],body[-1]
    require(last.end_lineno==node.end_lineno,"Uncertain function boundary")
    left=lines[first.lineno-1].encode()[:first.col_offset].decode()
    right=lines[last.end_lineno-1].encode()[last.end_col_offset:].decode()
    require(not right.strip() or right.lstrip().startswith("#"),"Trailing statements")
    report=definition(original.name,original.parameters,term).splitlines()[1:]
    if len(report)>1:require(not left.strip(),"Cannot fit a loop in a one-line body")
    end="\r\n"if lines[first.lineno-1].endswith("\r\n")else "\n"
    out="".join(lines[:first.lineno-1])+end.join(left+line[4:]for line in report)+right
    out+="".join(lines[last.end_lineno:])
    require(parse_python(out) is not None,"Replacement does not parse")
    return out


def extract_example(test):
    """A literal observation from a public assertion. Omit complex expressions, never eval."""
    if len(test)>8192:
        return None
    try:
        stmt,=ast.parse(test.strip()).body
        if not isinstance(stmt,ast.Assert):
            return None
        pred=stmt.test
        if isinstance(pred,ast.Compare) and len(pred.ops)==1 and isinstance(pred.ops[0],(ast.Eq,ast.Is)):
            call=pred.left
            wanted=value(ast.literal_eval(pred.comparators[0]))
        elif isinstance(pred,ast.Call):
            call=pred
            wanted=True
        elif isinstance(pred,ast.UnaryOp) and isinstance(pred.op,ast.Not):
            call=pred.operand
            wanted=False
        else:
            return None
        if not isinstance(call,ast.Call) or not isinstance(call.func,ast.Name) or call.keywords:
            return None
        row=[value(ast.literal_eval(a)) for a in call.args]
        return call.func.id,row,wanted
    except (ValueError,TypeError,SyntaxError,RecursionError,OverflowError):
        return None
