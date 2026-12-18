"""Independent execution of a statically closed group of local definitions.

All function texts keep their exact source. Joining namespaces is appropriate
only when every visible global reference retains the same unique binding.
Nothing here certifies an import side effect, package initializer or test runner.
"""
from __future__ import annotations

import ast,builtins
from dataclasses import dataclass

from . import lab
from .contracts import declarations,relative,globals_of,text,PREAMBLE,project_function
from .paths import digest,require
from .project import parse_python


@dataclass(frozen=True)
class Linked:
    source:str
    sources:tuple
    bindings:tuple
    semantics:str

    @property
    def identity(self):
        return digest(self.source.encode())


def link(project,path,name):
    """Preserve each name or decline. Use the existing projection for the common case."""
    try:isolated=project_function(project.source(path),path,name)
    except ValueError as e:
        if str(e)!="Other module required":raise
    else:
        return Linked(isolated.source,((path,project.manifest[path]),),
                      tuple(v["name"]for v in isolated.helpers),"single module projection")

    modules={}
    binds={}
    retained={}
    imported={}
    visiting=set()

    def module(f):
        if f not in modules:
            require(len(modules)<16,"Too many linked modules")
            source=project.source(f)
            tree=parse_python(source)
            require(tree,"Unknown helper")
            header=declarations(tree)
            require(not header[-1],"Unknown star import")
            modules[f]=(source,header)
        return modules[f]

    def bind(local,target):
        existing=binds.setdefault(local,target)
        require(existing==target,"Different bindings in linked functions")

    def walk(f,k):
        slot=f,k
        if slot in retained:return
        require(slot not in visiting and len(visiting)<14,"Unresolved cycle")
        source,(definitions,imports,blocked,star)=module(f)
        require(k not in blocked and k in definitions and len(retained)<14,"Missing unique linked definition")
        bind(k,("definition",f,k))
        visiting.add(slot)
        node=definitions[k]
        require(not node.decorator_list,"Decorated linked definition")
        body=text(node,source)
        retained[slot]=body
        for symbol in sorted(globals_of(body)):
            require(symbol not in blocked,"Invalidated symbol")
            if symbol in definitions:
                walk(f,symbol)
            elif symbol in imports:
                stmt,a=imports[symbol]
                if (isinstance(stmt,ast.Import)and a.name in lab.LIBRARIES or
                        isinstance(stmt,ast.ImportFrom)and not stmt.level and stmt.module in lab.LIBRARIES):
                    # Only this binding. An unrelated alias must not alter another module.
                    target=(ast.Import(names=[a])if isinstance(stmt,ast.Import)else
                            ast.ImportFrom(module=stmt.module,names=[a],level=0))
                    token=ast.unparse(target)
                    bind(symbol,("library",token))
                    imported[symbol]=token
                    continue
                require(isinstance(stmt,ast.ImportFrom)and stmt.module and a.name==symbol and not a.asname,
                        "Only direct unaliased function imports can be bound")
                pieces=relative(f,stmt)
                require(pieces and all(v.isidentifier()for v in pieces),"Unknown package")
                stem="/".join(pieces)
                options=[v for v in (stem+".py",stem+"/__init__.py") if v in project.files or v in project.omitted]
                require(len(options)==1 and options[0]in project.files,"Unknown or ambiguous local import")
                require((options[0],symbol)not in visiting,"Cross-module import cycle")
                walk(options[0],symbol)
            else:
                require(symbol in vars(builtins),"Unknown global reference")
                bind(symbol,("builtin",symbol))
        visiting.remove(slot)

    walk(path,name)
    terminal=retained.pop((path,name))
    prefix=PREAMBLE+"".join(q+"\n"for q in sorted(imported.values()))
    joined=prefix+"".join(body+(""if body.endswith("\n")else "\n")for k,body in sorted(retained.items()))+terminal
    lab.limits(joined,name)
    return Linked(joined,tuple((f,project.manifest[f])for f in sorted(modules)),
                  tuple(sorted(retained)),"directly linked functions, no initialization or dynamic import")
