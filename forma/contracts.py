"""Read existing examples with explicit ownership. Never run the test suite or import a project.

A callable is identified by its module, name and definition. References can be
followed across ordinary imports and package re-exports. Dynamic binding,
ambiguous ownership and non-literal cases stay outside the measured set.
"""
from __future__ import annotations

import ast
import builtins
from collections import Counter, defaultdict
from dataclasses import dataclass
import doctest
from functools import cached_property
from pathlib import PurePosixPath
import re
import symtable
import warnings

from . import lab
from .amend import validate
from .paths import canonical, digest, key, require
from .project import parse_python
from .python_edge import identifier


EXCEPTIONS = (ValueError,TypeError,SyntaxError,KeyError,IndexError,RecursionError,OverflowError)
PREAMBLE = "from __future__ import annotations\n"
DOCUMENTS = doctest.DocTestParser()


def literal(node, *, argument=False):
    """Use only the literal values that can reach the guest without changing type."""
    require(not any(isinstance(v,(ast.Call,ast.Starred)) for v in ast.walk(node)), "Non-literal")
    if argument:
        require(not any(isinstance(v,(ast.Tuple,ast.Set)) for v in ast.walk(node)), "Input type erased")
    ans=lab.sample(ast.literal_eval(node))
    require(len(canonical(ans))<=12000, "Large example")
    return ans


def signature(call, function):
    args=function.args
    params=[x.arg for x in args.posonlyargs+args.args]
    require(not args.vararg and not args.kwarg and not args.kwonlyargs, "Variable signature")
    fields=[literal(a,argument=True) for a in call.args]
    extra={k.arg:literal(k.value,argument=True) for k in call.keywords}
    require(len(extra)==len(call.keywords) and None not in extra, "Ambiguous call")
    for pos in range(len(fields),len(params)):
        name=params[pos]
        if name in extra and pos>=len(args.posonlyargs):
            fields.append(extra.pop(name))
        elif extra:
            index=pos-(len(params)-len(args.defaults))
            require(index>=0,"Missing parameter")
            fields.append(literal(args.defaults[index],argument=True))
        else:
            break
    require(not extra and len(params)-len(args.defaults)<=len(fields)<=len(params),
            "Wrong call signature")
    return fields


def blocks(node):
    """Names that can rebind a test subject inside this scope."""
    result=set()
    for c in ast.walk(node):
        if isinstance(c,ast.arg):result.add(c.arg)
        elif isinstance(c,ast.Name) and isinstance(c.ctx,(ast.Store,ast.Del)):result.add(c.id)
        elif isinstance(c,ast.alias):result.add(c.asname or c.name)
        elif isinstance(c,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)):result.add(c.name)
        elif isinstance(c,ast.ExceptHandler) and c.name:result.add(c.name)
    return result


def compare(statement):
    """Recognize only direct equality tests. Truthiness is not a Boolean contract."""
    if isinstance(statement,ast.Assert):
        t=statement.test
        if isinstance(t,ast.Compare) and len(t.ops)==1 and isinstance(t.ops[0],ast.Eq):
            left,right=t.left,t.comparators[0]
            if isinstance(left,ast.Call):return left,right,"assert"
            if isinstance(right,ast.Call):return right,left,"assert"
    if isinstance(statement,ast.Expr) and isinstance(statement.value,ast.Call):
        test=statement.value
        if (isinstance(test.func,ast.Attribute) and isinstance(test.func.value,ast.Name)
                and test.func.value.id=="self" and test.func.attr in
                ("assertEqual","assertListEqual","assertTupleEqual","assertDictEqual")
                and len(test.args)>=2):
            left,right=test.args[:2]
            if isinstance(left,ast.Call):return left,right,test.func.attr
            if isinstance(right,ast.Call):return right,left,test.func.attr
    return None


def relative(path,node):
    module=(node.module or "").split(".") if node.module else []
    if not node.level:return module
    parent=list(PurePosixPath(path).parent.parts)
    if node.level>len(parent):return []
    return parent[:len(parent)-node.level+1]+module


def text(node,body):
    return "".join(body.splitlines(keepends=True)[node.lineno-1:node.end_lineno])


def declarations(tree):
    """Unique top-level definitions, ordinary imports, and invalidating bindings."""
    definitions={}
    imports={}
    names=Counter()
    blocked=set()
    star=False
    for node in tree.body:
        if isinstance(node,ast.FunctionDef):
            names[node.name]+=1
            definitions[node.name]=node
        elif isinstance(node,(ast.ImportFrom,ast.Import)):
            for a in node.names:
                local=a.asname or a.name.split(".")[0]
                names[local]+=1
                star |= local=="*"
                imports[local]=(node,a)
        else:
            # Unknown module-level assignments invalidate the corresponding name.
            blocked.update(blocks(node))
    blocked.update(n for n,v in names.items() if v!=1)
    if star:blocked.update(names)
    return {k:v for k,v in definitions.items() if k not in blocked},imports,blocked,star


def exports(path,name,symbol):
    """Only import packages containing a unique static source path."""
    stmt,alias=symbol
    if isinstance(stmt,ast.ImportFrom):
        module=relative(path,stmt)
        return module,alias.name
    return [],name


def globals_of(body):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        table=symtable.symtable(PREAMBLE+body,"unit","exec")
    names=set()
    def visit(top):
        for x in top.get_symbols():
            if x.is_global()and x.is_referenced():
                names.add(x.get_name())
        for kid in top.get_children():
            visit(kid)
    visit(table)
    return names


@dataclass
class Slice:
    path: str
    name: str
    owner: str
    prefix: str
    body: str
    first: int
    cut: int
    end: int
    protected_to: int
    helpers: list

    @cached_property
    def source(self):
        return self.prefix+self.body

    @cached_property
    def identity(self):
        return digest(self.source.encode())

    def describe(self):
        return dict(path=self.path,name=self.name,source=self.owner,projection=self.identity,
                    line=self.first,dependencies=self.helpers,
                    semantics="isolated Python definitions, postponed annotations, literal JSON observations")

    def permits(self, action):
        return self.protected_to<=action.start<=action.end<=len(self.source.encode())

    def replace(self,original,action):
        require(digest(original.encode())==self.owner and self.permits(action),"Outside the target body")
        candidate=validate(self.source,action)
        target=candidate[len(self.prefix):]
        raw=original.encode()
        require(candidate.startswith(self.prefix) and raw[self.cut:self.end]==self.body.encode(),"Changed span")
        full=(raw[:self.cut]+target.encode()+raw[self.end:]).decode()
        original_def=parse_python(self.source).body[-1]
        updated=parse_python(candidate)
        require(updated and isinstance(updated.body[-1],ast.FunctionDef) and
                updated.body[-1].name==original_def.name and
                ast.dump(updated.body[-1].args)==ast.dump(original_def.args) and
                ast.get_docstring(updated.body[-1],clean=False)==ast.get_docstring(original_def,clean=False)
                and parse_python(full) is not None, "Contract or structure changed")
        position=self.cut+action.start-len(self.prefix.encode())
        old_len=len(action.old.encode())
        new_len=len(action.new.encode())
        data=full.encode()
        require(data[:position]+action.old.encode()+data[position+new_len:]==raw and
                raw[position:position+old_len]==action.old.encode(),"Reverse edit failed")
        return full,dict(line=1+raw[:position].count(b"\n"),start=position,old=action.old,new=action.new,
                         before=self.owner,after=digest(data),reversible=True)


def project_function(source,path,name,header=None):
    """Project a pure function plus only the local definitions it refers to.

    The body is byte-for-byte identical. The scope excludes initialization
    and runtime import behavior. A changed global or unknown callable blocks it.
    """
    if header is None:
        tree=parse_python(source)
        require(tree,"Unknown source")
        header=declarations(tree)
    definitions,imports,blocked,star=header
    require(name in definitions and not star,"Unresolved definition")
    target=definitions[name]
    require(not target.decorator_list,"Decorated function")
    retained={}
    direct={}
    needed=[name]
    while needed:
        keyname=needed.pop()
        if keyname in retained:continue
        f=definitions[keyname]
        require(not f.decorator_list and len(retained)<14, "Dependency outside projection")
        raw=text(f,source)
        retained[keyname]=raw
        for symbol in sorted(globals_of(raw)):
            require(symbol not in blocked,"Non-unique dependency")
            if symbol in definitions:
                needed.append(symbol)
            elif symbol in imports:
                module,a=imports[symbol]
                require((isinstance(module,ast.Import) and a.name in lab.LIBRARIES) or
                        (isinstance(module,ast.ImportFrom) and module.module in lab.LIBRARIES and not module.level),
                        "Other module required")
                direct[module.lineno]=ast.unparse(module)
            else:
                require(symbol in vars(builtins),"Missing global reference")
    body=retained.pop(name)
    prefix=PREAMBLE+"".join(row+"\n" for _,row in sorted(direct.items()))
    prefix+="".join(v.rstrip("\r\n")+"\n"for _,v in sorted(retained.items()))
    frames=source.splitlines(keepends=True)
    offset=len("".join(frames[:target.lineno-1]).encode())
    helpers=[dict(name=k,digest=digest(v.encode()))for k,v in sorted(retained.items())]
    statements=target.body[1:] if ast.get_docstring(target,clean=False) is not None else target.body
    require(statements,"No statement")
    first=statements[0]
    boundary=len(prefix.encode())+len("".join(frames[target.lineno-1:first.lineno-1]).encode())+first.col_offset
    item=Slice(path,name,digest(source.encode()),prefix,body,target.lineno,offset,
               offset+len(body.encode()),boundary,helpers)
    lab.limits(item.source,name)
    return item


@dataclass
class Obligation:
    unit: Slice
    examples: list
    origins: list

    @cached_property
    def address(self):
        return key([self.unit.path,self.unit.name])

    @cached_property
    def requirement(self):
        # A caller's required behavior can survive a new implementation.
        # Its measurement never does. The claim below binds both snapshots.
        return key([self.examples,[(i["path"],i["kind"],i["name"],i["owner"])for i in self.origins]])

    @cached_property
    def claim(self):
        return key([self.unit.describe(),self.examples,self.origins])

    def describe(self):
        return dict(signature=self.unit.describe(),subject=self.address,claim=self.claim,
                    support=self.examples,origins=self.origins,permission=None)


class Collection:
    """Collect obligations from project data. Ambiguous symbols do not acquire an owner."""
    def __init__(self,project):
        self.project=project
        self.trees={}
        self.names={}
        self.records=defaultdict(list)
        self.coverage=Counter()
        self.gaps=Counter()
        self.unknown=[]
        self.contracts={}
        self.conflicts=[]
        for path,file in project.files.items():
            if not path.endswith(".py"):continue
            self.coverage["modules"]+=1
            module=parse_python(file.body)if file.status=="parsed" else None
            if not module:
                self.skip(path,"No static module")
                continue
            self.trees[path]=module
            self.names[path]=declarations(module)
        for path,tree in self.trees.items():
            self.collect(path,tree)
        self.bind()
        # Do not keep full syntax forests after resolving ownership.
        self.trees.clear()
        self.names.clear()

    def skip(self,path,reason,name=None,line=None):
        self.gaps[reason]+=1
        if len(self.unknown)<512:
            self.unknown.append(dict(path=path,name=name,line=line,reason=reason))

    def resolve(self,path,symbol,seen=()):
        pair=(path,symbol)
        if pair in seen or len(seen)>=8 or path not in self.names:return
        defs,imports,blocked,star=self.names[path]
        if star or symbol in blocked:return
        if symbol in defs:return path,symbol
        if symbol not in imports:return
        mod,exposed=exports(path,symbol,imports[symbol])
        if not mod:return
        prefix="/".join(mod)
        candidates=[q for q in (prefix+".py",prefix+"/__init__.py") if q in self.names]
        if len(candidates)!=1:return
        return self.resolve(candidates[0],exposed,(*seen,pair))

    def save(self,path,reference,call,answer,line,kind):
        target,name=reference
        args=signature(call,self.names[target][0][name])
        expected=literal(answer)
        origin=dict(path=path,source=self.project.manifest[path],line=line,kind=kind,
                    owner=target,definition=self.project.manifest[target],name=name,permission=None)
        self.records[target,name].append((args,expected,origin))
        self.coverage[kind]+=1

    def collect(self,path,tree):
        defs,imports,blocked,star=self.names[path]
        for name,node in defs.items():
            self.coverage["functions"]+=1
            doc=ast.get_docstring(node,clean=False)
            if not doc or ">>>" not in doc:continue
            self.coverage["documented"]+=1
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    parsed=DOCUMENTS.get_examples(doc)
            except ValueError:
                self.skip(path,"Unparsed doctest",name,node.lineno)
                continue
            for sample in parsed:
                self.coverage["doctests"]+=1
                where=node.body[0].lineno+sample.lineno
                if sample.exc_msg or sample.options or not sample.want.strip():
                    self.skip(path,"Exception or special doctest",name,where)
                    continue
                try:
                    query=parse_python(sample.source)
                    response=parse_python(sample.want.strip())
                    require(query and response and len(query.body)==len(response.body)==1
                            and isinstance(query.body[0],ast.Expr) and isinstance(response.body[0],ast.Expr),
                            "Nonliteral doctest")
                    call=query.body[0].value
                    require(isinstance(call,ast.Call) and isinstance(call.func,ast.Name)
                            and call.func.id==name,"Indirect doctest")
                    self.save(path,(path,name),call,response.body[0].value,where,"doctest")
                except EXCEPTIONS:
                    self.skip(path,"Indirect or nonliteral doctest",name,where)
        # A nested, conditional or parametrized assertion may not stand on its own.
        scopes=[(tree.body,set())]
        for node in tree.body:
            members=node.body if isinstance(node,ast.ClassDef)else [node]
            for f in members:
                if isinstance(f,ast.FunctionDef)and f.name.startswith("test") and not f.decorator_list:
                    scopes.append((f.body,blocks(f)))
        for statements,shadow in scopes:
            for stmt in statements:
                candidate=compare(stmt)
                if not candidate:continue
                call,wanted,label=candidate
                self.coverage["assertions_seen"]+=1
                if not isinstance(call.func,ast.Name) or call.func.id in shadow:
                    self.skip(path,"Indirect assertion or local binding",line=stmt.lineno)
                    continue
                name=call.func.id
                ref=self.resolve(path,name)
                if ref is None:
                    self.skip(path,"Unresolved assertion owner",name,stmt.lineno)
                    continue
                try:
                    self.save(path,ref,call,wanted,stmt.lineno,label)
                except EXCEPTIONS:
                    self.skip(path,"Nonliteral assertion",name,stmt.lineno)

    def bind(self):
        for (path,name),entries in sorted(self.records.items()):
            unique={}
            evidence=[]
            try:
                for args,y,origin in entries:
                    mark=key(args)
                    if mark in unique and not lab.equal(unique[mark][1],y):
                        self.conflicts.append(dict(path=path,name=name,inputs=args,records=entries))
                        raise ValueError("Contradictory expectations")
                    unique[mark]=(args,y)
                    evidence.append(origin)
                require(len(unique)<=128,"Too many observations")
                body=self.project.source(path)
                unit=project_function(body,path,name,self.names[path])
                job=Obligation(unit,list(unique.values()),evidence)
                self.contracts[job.address]=job
            except EXCEPTIONS as err:
                self.skip(path,str(err)[:110] or type(err).__name__,name)
        self.coverage.update(subjects=len(self.records),executable=len(self.contracts),
            unique_inputs=sum(len(o.examples)for o in self.contracts.values()),
            conflicts=len(self.conflicts))

    def describe(self):
        return dict(coverage=dict(self.coverage),excluded=dict(self.gaps),
               project=self.project.summary(),conflicts=self.conflicts,omissions=self.unknown,
               signature=key({k:v.claim for k,v in self.contracts.items()}),
               scope="literal positive examples and statically owned Python projections")
