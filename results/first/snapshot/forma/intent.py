"""Interpret a brief, look for demonstrations and preserve the unanswered parts.

The stored words are observations. Everything inferred about their meaning
remains a hypothesis. User-approved external writes are outside this prototype.
"""
from __future__ import annotations

import ast
from collections import Counter, defaultdict
from dataclasses import dataclass,field
import doctest
from functools import lru_cache
from pathlib import PurePosixPath
import re
import sys
import warnings

from .concepts import value
from .imagine import Situation
from .paths import STUDY, require, key, sha
from .project import parse_python,relpath
from .python_edge import functions,identifier,extract_example


@lru_cache(maxsize=1)
def readers():
    if str(STUDY) not in sys.path:
        sys.path.insert(0,str(STUDY))
    from interleave import TwoViews
    return TwoViews()


def signed(text,names=(),focus=0,mode="full"):
    """Read candidate actions for up to three named roles, without treating consensus as truth."""
    require(isinstance(text,str)and text.strip()and len(text)<65536,"Missing or oversized brief")
    status=dict(request=key(text),participants=list(names),focus=focus,reader=mode,permission=None,
                proposals=[],unknown=[],resolved=False,source="request wording")
    if mode=="off":
        status["unknown"].append("Language reader disabled")
        return status
    names=list(names)or ["project"]
    status["participants"]=names
    sensor=readers()
    try:
        g=sensor.graph(names,focus,text)
        status["evidence"]=g
        for edge in g["possible"]:
            status["proposals"].append(dict(subject=names[int(edge[0])],
                predicate=edge[1:].lstrip("!"),desired="!" not in edge,agreement=edge in g["common"],
                contested=edge.replace("!","")in g["conflicts"]))
        if g["disagreements"]:
            status["unknown"].append("Competing interpretations")
        if g["conflicts"]:
            status["unknown"].append("Positive and negative readings coexist")
        if not g["possible"]:
            status["unknown"].append("No mapped operation")
    except (ValueError,TypeError,IndexError) as err:
        status["unknown"].append("Outside language coverage: "+str(err))
    if mode=="receipt":
        # The time/person study addressed receipt validity. It cannot certify arbitrary requests.
        try:
            status["receipt"]=sensor.ask(text)
        except (ValueError,IndexError):
            status["unknown"].append("Unresolved evidence identity")
    status["unknown"].append("Coverage of prose is unverified")
    return status


@dataclass
class Goal:
    name:str
    path:str
    names:tuple
    examples:list
    origins:list
    old:object=None
    assisted:bool=False
    def __post_init__(self):
        require(identifier(self.name)and all(map(identifier,self.names)) and len(self.examples)==len(self.origins),
                "Malformed observation")
        require(self.path.endswith(".py"),"Python source required")
        relpath(self.path)
        sit=Situation(self.examples)
        require(len(self.names)==sit.input_n and len(set(self.names))==len(self.names),"Signature does not match")

    @property
    def identity(self):
        return key(self.describe())

    def describe(self):
        return dict(name=self.name,path=self.path,parameters=list(self.names),calls=len(self.examples),
                    examples=self.examples,origins=self.origins,assisted=self.assisted,
                    previous=self.old.term.code if self.old and self.old.term else None,
                    source=key(self.old.declaration) if self.old else None,created=self.old is None)


def public_examples(text):
    """Recognize common literal assertions, arrows and unambiguous doctests in a public brief."""
    for i,line in enumerate(text.splitlines(),1):
        content=line.strip()
        if content.startswith("assert "):
            parsed=extract_example(content)
            if parsed:
                yield i,parsed
        elif " -> " in content or " => " in content:
            bits=re.split(" (?:->|=>) ",content)
            if len(bits)==2:
                parsed=extract_example("assert "+bits[0]+" == "+bits[1])
                if parsed:
                    yield i,parsed
    if ">>>"in text:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            try:
                for example in doctest.DocTestParser().get_examples(text):
                    if example.options or example.exc_msg or not example.want.strip():
                        continue
                    item=extract_example(f"assert {example.source.strip()} == {example.want.strip()}")
                    if item:
                        yield example.lineno+1,item
            except (ValueError,SyntaxError,RecursionError):
                return


def providers(project):
    mapping=defaultdict(list)
    for path,f in project.files.items():
        if f.status=="parsed"and path.endswith(".py"):
            for name,line,last in f.symbols:
                mapping[name].append(path)
    return mapping


def test_examples(project,selected,locations):
    # The only verified static ownership here is an unaliased direct import or a definition
    # in the same file. Dynamic dispatch, shadowing and runner fixtures remain outside scope.
    for path,f in project.files.items():
        if f.status!="parsed" or not path.endswith(".py") or f.body is None:
            continue
        if not (set(f.calls)&selected or any(n in selected for n,*_ in f.symbols)):
            continue
        tree=parse_python(f.body)
        imported=defaultdict(set)
        for node in tree.body:
            if isinstance(node,ast.ImportFrom):
                for name in node.names:
                    if name.asname is None:
                        from .project import _dependency_names
                        for src in _dependency_names(f,"."*node.level+(node.module or "")):
                            if src in locations.get(name.name,[]):
                                imported[name.name].add(src)
            if isinstance(node,ast.FunctionDef) and node.name in selected and node.name in locations:
                imported[node.name].add(path)
                doc=ast.get_docstring(node)
                if doc:
                    for offset,(name,args,y)in public_examples(doc):
                        if name==node.name:
                            yield name,args,y,dict(kind="doctest",path=path,source=f.receipt,
                                                  function_line=node.lineno,example_line=offset,owner=path)
        for node in ast.walk(tree):
            if isinstance(node,ast.Assert):
                try:
                    parsed=extract_example(ast.unparse(node))
                except RecursionError:
                    continue
                if parsed and parsed[0]in selected:
                    name,args,y=parsed
                    claims=imported[name]
                    owner=next(iter(claims)) if len(claims)==1 else None
                    yield name,args,y,dict(kind="assertion",path=path,line=node.lineno,
                                           source=f.receipt,owner=owner)


def resolve(project,text,focused,*,supplied=(),allow_new=False,limit=8):
    """Bind desired behavior by source ownership. Keep ambiguous and failed bindings."""
    definitions=providers(project)
    names=set(re.findall(r"\b[a-zA-Z_]\w*\b",text))
    examples=defaultdict(list)
    open_items=[]
    options={}
    for i,(name,args,y)in public_examples(text):
        examples[name].append((args,y,dict(kind="brief",line=i,source=key(text))))
    missing_syntax=[i for i,line in enumerate(text.splitlines(),1)
                    if line.strip().startswith("assert ") and not extract_example(line)]
    if missing_syntax:
        open_items.append(dict(problem="Unparsed request assertions",lines=missing_syntax))
    for spec in supplied:
        name=spec["name"]
        require(identifier(name) and name not in options,"Invalid or duplicate explicit target")
        options[name]=spec
        for args,y in spec["examples"]:
            examples[name].append((args,y,dict(kind="supplied",source=key(spec))))
    active=(names&definitions.keys())|set(examples)|set(options)
    automatic=False
    if not active:
        candidates=[path for path in focused[:3] if path.endswith(".py")]
        active={name for name,paths in definitions.items() if len(paths)==1 and paths[0] in candidates}
        automatic=True
    for name,args,y,origin in test_examples(project,active,definitions):
        if not origin["owner"]:
            open_items.append(dict(name=name,problem="Evidence owner missing",origin=origin))
            continue
        examples[name].append((args,y,origin))
    goals=[]
    if not examples:
        open_items.append(dict(problem="No checkable input and result found",mentions=sorted(active)[:20]))
    for name in sorted(set(examples)|set(options)):
        observations=examples[name]
        if len(goals)>=limit:
            open_items.append(dict(name=name,problem="Concurrent task budget"))
            continue
        spec=options.get(name,{})
        paths=definitions.get(name,[])
        chosen=spec.get("path")
        try:
            if chosen:
                require(chosen in paths or chosen not in project.files and allow_new,"Conflicting explicit location")
            else:
                require(len(paths)<=1,"Multiple definitions")
                chosen=paths[0] if paths else f"proposed/{name}.py"
            require(observations,"Empty behavior")
            if chosen in project.files:
                source=project.source(chosen)
                f=next((x for x in functions(source)if x.name==name),None)
                require(f is not None,"Unsupported definition")
                params=f.parameters
            else:
                require(allow_new,"New symbol requires a creation request")
                params=tuple(spec.get("parameters") or (f"x{i}"for i in range(len(observations[0][0]))))
                f=None
            require(all(o.get("owner",chosen)==chosen for _,_,o in observations),"Conflicting source owner")
            if automatic:
                # A likely relationship is suitable for a diagnosis, never an unsolicited rewrite.
                old_result=None
                if f and f.term:
                    from .concepts import execute,same
                    old_result=execute(f.term,[r for r,_,_ in observations])
                if old_result is None or all(same(x,y) for x,(_,y,_)in zip(old_result,observations)):
                    continue
            g=Goal(name,chosen,params,[(args,y)for args,y,_ in observations],
                   [o for _,_,o in observations],f,bool(spec))
            goals.append(g)
        except (ValueError,TypeError,IndexError)as err:
            open_items.append(dict(name=name,problem=str(err),origins=[o for _,_,o in observations]))
    if automatic and goals:
        open_items.append(dict(problem="Target inferred from failures",names=[g.name for g in goals]))
    return goals,open_items
