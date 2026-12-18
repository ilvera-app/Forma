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


def assertion_scopes(tree):
    from .contracts import blocks
    scopes={}
    for stmt in tree.body:
        if isinstance(stmt,ast.Assert):scopes[stmt]=set()
        functions_=stmt.body if isinstance(stmt,ast.ClassDef)else [stmt]
        for f in functions_:
            if isinstance(f,ast.FunctionDef)and f.name.startswith("test")and not f.decorator_list:
                local=blocks(f)
                for item in f.body:
                    if isinstance(item,(ast.Assert,ast.Expr)):scopes[item]=local
    return scopes


def test_call(node):
    """Recognize only positional literal inputs and equality or Boolean obligations."""
    from .contracts import compare,literal,EXCEPTIONS
    candidate=compare(node)
    if candidate:
        call,reference,kind=candidate
        if not isinstance(call.func,ast.Name):return None,None
        subject=call.func.id
        if call.keywords:return subject,None
        try:
            args=[literal(a,argument=True)for a in call.args]
            answer=ast.literal_eval(reference)
            if kind=="assertListEqual"and type(answer)is not list:return subject,None
            return subject,(subject,args,value(answer))
        except EXCEPTIONS:return subject,None
    if isinstance(node,ast.Assert):
        try:
            example=extract_example(ast.unparse(node))
            if example:return example[0],example
        except EXCEPTIONS:pass
    return None,None


def new_imports(project,text,definitions=None):
    """A missing definition is only a possible destination, never a new authority.

    Bind direct ordinary imports inside a local Python package. Do not infer a
    package layout or overwrite a module that is present but unrecognized.
    """
    from .contracts import declarations,relative
    known=definitions if definitions is not None else providers(project)
    candidates=set(re.findall(r"\b[a-zA-Z_]\w*\b",text))-set(known)
    imports=defaultdict(set)
    failures=[]
    prohibited=set()
    for path,entry in project.files.items():
        if entry.status!="parsed" or not path.endswith(".py") or not candidates.intersection(entry.calls):continue
        tree=parse_python(entry.body)
        if tree is None:continue
        _,names,blocked,star=declarations(tree)
        scopes=assertion_scopes(tree)
        for node in ast.walk(tree):
            if not isinstance(node,(ast.Assert,ast.Expr)):continue
            subject,ex=test_call(node)
            if subject not in candidates or subject not in names:continue
            stmt,a=names[subject]
            if not isinstance(stmt,ast.ImportFrom):continue
            pieces=relative(path,stmt)
            if not pieces:continue
            stem="/".join(pieces)
            destination=stem+".py"
            local=(len(pieces)>1 and "/".join(pieces[:-1])+"/__init__.py"in project.files)
            if len(pieces)==1 and stem not in sys.stdlib_module_names:
                # The test file or explicit user request must refer to this prospective module.
                local=destination in text or PurePosixPath(path).name in (stem+"_test.py","test_"+stem+".py")
            # A present but unsupported owner cannot be treated as a missing file.
            existing=(destination in project.files or stem+"/__init__.py"in project.files or
                      destination in project.omitted or any(k.startswith(stem+"/")for k in project.files))
            if (not local or existing or a.asname is not None or a.name!=subject or star or subject in blocked or
                    node not in scopes or subject in scopes[node]or not ex or ex[0]!=subject or
                    not all(identifier(part)for part in pieces)):
                prohibited.add(subject)
                failures.append(dict(name=subject,problem="No unique local owner for a new function",path=path,line=node.lineno))
                continue
            imports[subject].add(destination)
    result={name:sorted(paths)for name,paths in imports.items()if name not in prohibited}
    return result,failures


def participants(project,text,supplied=(),allow_new=False):
    """Names mentioned in prose and present in this snapshot. No action or permission is inferred."""
    locations=providers(project)
    inventory=set(locations)
    if allow_new:inventory.update(new_imports(project,text,locations)[0])
    inventory.update(e["name"]for e in supplied)
    inventory.update(p.rsplit("/",1)[-1].rsplit(".",1)[0]for p in project.files)
    cited=list(dict.fromkeys(t for t in re.findall(r"\b[a-zA-Z_]\w*\b",text)
                            if t in inventory and 1<len(t)<=80))
    # Keep an explicit reference to the whole project. Excess roles cannot be silently discarded.
    if "project" in text.casefold().split() and "project"not in cited:
        cited.append("project")
    return cited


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
        from .contracts import declarations
        _,_,blocked,star=declarations(tree)
        scopes=assertion_scopes(tree)
        for node in ast.walk(tree):
            if not isinstance(node,(ast.Assert,ast.Expr)):continue
            subject,parsed=test_call(node)
            if parsed and subject in selected:
                name,args,y=parsed
                claims=imported[name]
                grounded=not star and subject not in blocked and node in scopes and subject not in scopes[node]
                owner=next(iter(claims)) if grounded and len(claims)==1 else None
                yield name,args,y,dict(kind="assertion",path=path,line=node.lineno,
                                       source=f.receipt,owner=owner)


def documented_examples(project,labels,sources=None):
    """Public examples with location and revision. Discovered prose is never permission."""
    shown={}
    for path,item in project.files.items():
        if sources is not None and path not in sources:
            continue
        if not path.endswith((".md",".rst",".txt"))or not item.body:
            continue
        for line,(name,args,y)in public_examples(item.body):
            if name in labels:
                shown.setdefault(name,[]).append(dict(source=item.receipt,path=path,line=line,arguments=args,
                                                      statement=y,authority=None))
    return shown


def resolve(project,text,focused,*,supplied=(),allow_new=False,limit=8,documents=(),inferred=None):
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
    if allow_new:
        destinations,problems=new_imports(project,text,definitions)
        for label,paths in destinations.items():
            definitions[label]=paths
            requested=options.get(label,{}).get("path")
            if len(paths)!=1 or requested and requested!=paths[0]:
                open_items.append(dict(name=label,problem="Conflicting locations for a requested function"))
        open_items.extend(problems)
    active=(names&definitions.keys())|set(examples)|set(options)
    automatic=False
    if not active:
        candidates=[path for path in focused[:3] if path.endswith(".py")]
        active={name for name,paths in definitions.items() if len(paths)==1 and paths[0] in candidates}
        automatic=True
    if documents:
        # A document can constrain an explicitly named subject, never add unrelated edits.
        used=set()
        shown={} if automatic else documented_examples(project,active,documents)
        for name,statements in shown.items():
            for record in statements:
                used.add(record["path"])
                origin=dict(kind="explicit document",path=record["path"],source=record["source"],
                            line=record["line"],authority=None)
                examples[name].append((record["arguments"],record["statement"],origin))
        for path in sorted(set(documents)-used):
            open_items.append(dict(problem="No example in requested document for a named subject",path=path))
    for name,args,y,origin in test_examples(project,active,definitions):
        if not origin["owner"]:
            open_items.append(dict(name=name,problem="Evidence owner missing",origin=origin))
            continue
        examples[name].append((args,y,origin))
    if inferred is not None:
        from .inversion import Inference
        require(isinstance(inferred,Inference)and not automatic,"Unbound caller requirements")
        inferred.bind(project,text,active,examples,open_items)
    goals=[]
    if not examples:
        open_items.append(dict(problem="No checkable input and result found",mentions=sorted(active)[:20]))
    if not automatic:
        for name in sorted(active-set(examples)-set(options)):
            open_items.append(dict(name=name,problem="Named behavior has no owned examples"))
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
