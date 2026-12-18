"""Follow the effects of a proposed change through ordinary import and call edges.

This models statically resolved, side-effect-free, direct Python calls. It does
not execute module initializers, decorators, fixtures, plugins or monkey patches.
Those are outside the claim even when every interpretable assertion succeeds.
"""
from __future__ import annotations

import ast
from collections import defaultdict, Counter
from dataclasses import dataclass
import difflib

from .concepts import Term,Outside,arg,value,execute,same
from .intent import Goal
from .paths import key,require,digest
from .python_edge import functions,_block,definition,replace,extract_example,render
from .project import Project,_dependency_names,parse_python


def assertion_identity(path,node,parents,roles):
    """Keep obligations stable across edits to siblings, but never reuse measurements.

    Both snapshots are evaluated independently. A change to a guard, callable
    binding, scope, contract, or tested expression makes a different obligation.
    """
    guards=[]
    child=node
    while child in parents:
        outer,field=parents[child]
        if isinstance(outer,(ast.FunctionDef,ast.AsyncFunctionDef)):
            guards.append((outer.name,ast.dump(outer.args),[ast.dump(d) for d in outer.decorator_list]))
        elif isinstance(outer,ast.ClassDef):
            guards.append((outer.name,[ast.dump(c)for c in outer.bases]))
        elif not isinstance(outer,ast.Module):
            # Keep control context and which side of a branch owns the assertion.
            guard=[ast.dump(v)for k,v in ast.iter_fields(outer)
                   if isinstance(v,ast.AST) and k not in ("body","orelse","finalbody")]
            guards.append((type(outer).__name__,field,guard))
        child=outer
    return key([path,guards,ast.dump(node),sorted(roles)])


class Connections:
    def __init__(self,project,emitted=None):
        self.project=project
        self.emitted=emitted or {}
        self.modules={}
        self.functions={}
        self.stack=set()
        self.walk=set()

    def module(self,path):
        if path in self.modules:
            return self.modules[path]
        f=self.project.files.get(path)
        require(f and f.status=="parsed"and f.body,"Unavailable module",Outside)
        tree=parse_python(f.body)
        direct={}
        imports=defaultdict(set)
        hidden=set()
        counts=Counter()
        for node in tree.body:
            if isinstance(node,ast.FunctionDef):
                counts[node.name]+=1
                direct[node.name]=node
            elif isinstance(node,(ast.ClassDef,ast.AsyncFunctionDef)):
                hidden.add(node.name)
            elif isinstance(node,ast.ImportFrom):
                paths=set(_dependency_names(f,"."*node.level+(node.module or "")))
                for a in node.names:
                    require(a.name!="*","Uncertain import",Outside)
                    local=a.asname or a.name
                    counts[local]+=1
                    options=paths & self.project.files.keys()
                    if not options:
                        hidden.add(local)
                    for target in options:
                        imports[local].add((target,a.name))
            elif isinstance(node,ast.Import):
                for a in node.names:
                    hidden.add(a.asname or a.name.split(".")[0])
            else:
                hidden.update(n.id for n in ast.walk(node) if isinstance(n,ast.Name) and isinstance(n.ctx,ast.Store))
        hidden.update(k for k,n in counts.items() if n>1)
        self.modules[path]=tree,direct,imports,hidden
        return self.modules[path]

    def inline(self,path,name,depth=0):
        k=path,name
        require(depth<=9 and k not in self.stack,"Cyclic or deep call",Outside)
        if k in self.functions:
            fn,links=self.functions[k]
            self.walk.update(links)
            return fn
        tree,direct,imports,hidden=self.module(path)
        require(name not in hidden,"Name may be shadowed",Outside)
        if name not in imports and name not in direct:
            return None
        self.stack.add(k)
        before=self.walk
        self.walk={k}
        try:
            if name in imports:
                require(len(imports[name])==1,"Import ownership unclear",Outside)
                mod,remote=next(iter(imports[name]))
                fn=self.inline(mod,remote,depth+1)
                require(fn is not None,"Unresolved external call",Outside)
            else:
                node=direct[name]
                a=node.args
                require(not node.decorator_list and not(a.vararg or a.kwarg or a.kwonlyargs or a.posonlyargs or a.defaults)
                        and len(a.args)<=12,"Unsupported function",Outside)
                env={v.arg:arg(i)for i,v in enumerate(a.args)}
                if k in self.emitted:
                    # An earlier simulation can explain a loop only if the
                    # actual printed AST has exactly the same implementation.
                    from .python_edge import used_builtins
                    t=self.emitted[k]
                    require(not used_builtins(t).intersection(set(imports)|set(direct)|hidden),
                               "Possible shadowed operation",Outside)
                    documented=ast.get_docstring(node,clean=False)is not None
                    expected=ast.parse(definition(name,tuple(env),t)).body[0]
                    actual=node.body[1:]if documented else node.body
                    require([ast.dump(q)for q in actual]==[ast.dump(q)for q in expected.body],
                                "Unbound printed operation",Outside)
                    body=t
                else:
                    body=_block(node.body,env,lambda label:self.inline(path,label,depth+1))
                require(body.size<=120 and body.depth<=20,"Expansion limit",Outside)
                fn=(body,len(env))
            self.functions[k]=fn,self.walk.copy()
            return fn
        finally:
            self.stack.remove(k)
            before.update(self.walk)
            self.walk=before

    def observe(self,path,name,args):
        self.walk=set()
        try:
            fn=self.inline(path,name)
            if fn is None or fn[1]!=len(args):
                return None
            result=execute(fn[0],[args])
            if result is None:
                return None
            return result[0]
        except (ValueError,TypeError,KeyError,RecursionError,IndexError):
            return None

    def consequences(self,changes,limit=256):
        # A newly created path has no old implementation or prior clients
        # in this index. The after-image re-resolves imports independently.
        roots={p for p,name in changes if p in self.project.files}
        possible=set(self.project.close(roots,hints=True))
        items=[]
        unsupported=0
        inspected=0
        exhausted=False
        for path in sorted(possible):
            f=self.project.files[path]
            if f.status!="parsed" or not path.endswith(".py"):
                continue
            tree=parse_python(f.body)
            parents={child:(outer,field)for outer in ast.walk(tree)for field,sub in ast.iter_fields(outer)
                     for child in (sub if isinstance(sub,list)else [sub])if isinstance(child,ast.AST)}
            occurrences=Counter()
            for node in ast.walk(tree):
                if not isinstance(node,ast.Assert):
                    continue
                if inspected>=limit:
                    exhausted=True
                    break
                inspected+=1
                try:
                    parsed=extract_example(ast.unparse(node))
                except RecursionError:
                    parsed=None
                if not parsed:
                    unsupported+=1
                    continue
                label,row,wanted=parsed
                answer=self.observe(path,label,row)
                if not self.walk.intersection(changes):
                    unsupported+=int(answer is None)
                    continue
                marker=assertion_identity(path,node,parents,self.walk)
                occurrences[marker]+=1
                evidence=dict(path=path,line=node.lineno,source=f.receipt,revision=self.project.revision,
                         claim=key([marker,occurrences[marker]]),
                         name=label,args=row,expected=wanted,observed=answer,
                         correct=None if answer is None else same(answer,wanted),
                         roles=[list(pair)for pair in sorted(self.walk)])
                items.append(evidence)
            if exhausted:
                break
        return dict(checks=items,passed=sum(v["correct"]is True for v in items),
                    failed=sum(v["correct"]is False for v in items),
                    undecided=sum(v["correct"]is None for v in items),unresolved_ownership_or_syntax=unsupported,
                    inspected=inspected,cap=exhausted,paths=sorted(possible),
                    claim="modeled direct calls only",source=self.project.revision)


def overlay(project,plans,protected=()):
    """Combine nonoverlapping candidate edits and check scope against the same base."""
    changes=defaultdict(list)
    for goal,t in plans:
        require(goal.path not in protected,"Requested path is protected")
        changes[goal.path].append((goal,t))
    files=[]
    for path,edits in sorted(changes.items()):
        text=project.source(path) if path in project.files else ""
        names=set()
        for goal,t in sorted(edits,key=lambda v:-(v[0].old.line if v[0].old else -1)):
            require(goal.name not in names,"Duplicate goal")
            names.add(goal.name)
            if goal.old:
                if goal.old.term and t.identity==goal.old.term.identity:
                    continue
                text=replace(text,goal.old,t)
            else:
                require(path not in project.files,"New source target already exists")
                text+=("\n" if text else "")+definition(goal.name,goal.names,t)
        require(text and len(text.encode())<=512*1024,"Missing or oversized proposal")
        try:
            compile(text,path,"exec",dont_inherit=True)
        except (SyntaxError,ValueError,RecursionError,OverflowError)as err:
            raise ValueError("Invalid Python module")from err
        files.append((path,project.manifest.get(path),text))
    branch=project.imagine(project.revision,files)
    for goal,t in plans:
        if goal.old and goal.old.term and t.identity==goal.old.term.identity:
            continue
        tree=parse_python(branch.source(goal.path))
        node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==goal.name)
        expected=ast.parse(definition(goal.name,goal.names,t)).body[0]
        body=node.body[1:]if ast.get_docstring(node,clean=False)is not None else node.body
        require([v.arg for v in node.args.args]==list(goal.names)and
                [ast.dump(v)for v in body]==[ast.dump(v)for v in expected.body],
                "Emitted function differs from its isolated execution")
    require(all(project.manifest.get(p)==branch.manifest.get(p)for p in protected),"Lost protected source")
    return branch


def changes(project,branch):
    diff=[]
    for path in sorted(project.files.keys()|branch.files.keys()):
        if project.manifest.get(path)==branch.manifest.get(path):
            continue
        require(not any(ord(v)<32 for v in path),"Cannot represent a control character in a patch path")
        before=project.source(path).splitlines(keepends=True) if path in project.files else []
        after=branch.source(path).splitlines(keepends=True) if path in branch.files else []
        if not (before or after):
            # A traditional unified diff has no content hunk for a zero-byte file.
            diff.extend([f"diff --git a/{path} b/{path}\n",
                         "new file mode 100644\n"if path in branch.files else "deleted file mode 100644\n"])
            continue
        def lines(raw):
            return [r if r.endswith("\n") else r+"\n\\ No newline at end of file\n" for r in raw]
        diff.extend(difflib.unified_diff(lines(before),lines(after),fromfile="a/"+path if path in project.files else "/dev/null",
                                         tofile="b/"+path if path in branch.files else "/dev/null",lineterm="\n"))
    return "".join(diff)


def impact(base,branch,targets,*,limit=256,emitted=None):
    """Compare every affected literal assertion still present in the two maps."""
    earlier=Connections(base).consequences(targets,limit)
    later=Connections(branch,emitted).consequences(targets,limit)
    def identity(r):
        return r["claim"]
    known={identity(r):r for r in earlier["checks"]}
    now={identity(r):r for r in later["checks"]}
    require(len(known)==len(earlier["checks"])and len(now)==len(later["checks"]) and
            all(r["revision"]==base.revision for r in known.values()) and
            all(r["revision"]==branch.revision for r in now.values()),"Duplicate or stale observation")
    wins=[r for k,r in now.items() if r["correct"] is True and known.get(k,{}).get("correct")is False]
    regress=[r for k,r in now.items() if r["correct"] is False and known.get(k,{}).get("correct")is True]
    lost=[r for k,r in known.items()if r["correct"] is True and now.get(k,{}).get("correct")is None]
    return dict(before=earlier,after=later,fixed=wins,regressions=regress,lost=lost,
                inconclusive=bool(later["undecided"]or later["cap"]or lost))
