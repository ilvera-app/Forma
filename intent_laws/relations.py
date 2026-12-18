"""A narrow relational intent path for repeated unary operations. No application of edits."""
from __future__ import annotations
import ast,copy,re,difflib,itertools
from dataclasses import dataclass,asdict
from forma import lab
from forma.paths import key,require


@dataclass(frozen=True)
class FixedPoint:
    name:str
    module:str
    seed:str
    wanted:str
    observed:str
    lines:tuple
    origin:str


def extract(text):
    """Treat transcript outputs as observations unless explicitly approved."""
    imports={}
    examples=[]
    lines=text.splitlines()
    for i,line in enumerate(lines[:-1]):
        if not line.strip().startswith(">>> "):continue
        try:
            statement=ast.parse(line.strip()[4:]).body[0]
            if isinstance(statement,ast.ImportFrom):
                for a in statement.names:
                    if not a.asname and not statement.level:imports.setdefault(a.name,set()).add(statement.module)
                continue
            if not isinstance(statement,ast.Expr):continue
            call=statement.value
            if not isinstance(call,ast.Call)or len(call.args)!=1 or call.keywords or not isinstance(call.func,ast.Name):continue
            value=ast.literal_eval(lines[i+1].strip())
            if not isinstance(value,str):continue
            tag=lines[i+1][lines[i+1].rfind("#")+1:]if "#"in lines[i+1]else ""
            positive=bool(re.fullmatch(r"\s*(?:<-|->)?\s*(?:fine|good|correct|ok|expected)\s*[.!]?\s*",tag,re.I))
            negative=bool(re.fullmatch(r"\s*(?:<-|->)?\s*(?:bad|wrong|incorrect|unexpected)\s*[.!]?\s*",tag,re.I))
            examples.append((i+1,call,value,positive,negative))
        except (ValueError,SyntaxError,IndexError,TypeError,RecursionError):continue
    laws=[]
    for i,call,y,pos,neg in examples:
        name=call.func.id
        if not pos or len(imports.get(name,set()))!=1:continue
        arg=call.args[0]
        if not isinstance(arg,ast.Constant)or not isinstance(arg.value,str):continue
        for j,outer,z,_,bad in examples:
            if not bad or outer.func.id!=name or ast.dump(outer.args[0])!=ast.dump(call)or y==z:continue
            if not re.search(r"\b(?:should|must|needs? to) be idempotent\b",text,re.I):continue
            laws.append(FixedPoint(name,next(iter(imports[name])),arg.value,y,z,(i,j),key(text)))
    return laws


def resolve(law,read_file):
    stem=law.module.replace(".","/")
    sources=[]
    for path in (stem+".py",stem+"/__init__.py"):
        text=read_file(path)
        if text is None:continue
        t=ast.parse(text)
        for f in t.body:
            if isinstance(f,ast.FunctionDef)and f.name==law.name:sources.append((path,text,f))
    require(len(sources)==1,"No unique direct definition")
    path,text,f=sources[0]
    require(len(f.args.args)==1 and not (f.args.kwonlyargs or f.args.posonlyargs or f.args.vararg or f.args.kwarg or f.decorator_list),"Non-unary interface")
    return path,text,f


def edits(fn):
    """Enumerate local omissions and generic literal substitutions in a string pipeline."""
    calls=[x for x in ast.walk(fn)if isinstance(x,ast.Call)and isinstance(x.func,ast.Attribute)]
    literals=sorted({x.value for x in ast.walk(fn)if isinstance(x,ast.Constant)and isinstance(x.value,str)and len(x.value)==1})
    base=fn.args.args[0].arg
    seen=set()
    for node in calls:
        recv=node.func.value
        options=[]
        if not node.args and not node.keywords:
            options.append((node,ast.unparse(recv),"omit"))
        for left,right in itertools.permutations(literals,2):
            for count in ("",", 1"):
                expr=f"{ast.unparse(recv)}.replace({left!r}, {right!r}{count})"
                options.append((recv,expr,"substitute"))
        for original,new,kind in options:
            if original.lineno!=original.end_lineno:continue
            altered=copy.deepcopy(fn)
            field=next(n for n in ast.walk(altered)if type(n)is type(original)and getattr(n,"lineno",0)==original.lineno
                and n.col_offset==original.col_offset and n.end_col_offset==original.end_col_offset)
            replacement=ast.parse(new,mode="eval").body
            class Rewrite(ast.NodeTransformer):
                def visit(self,n):
                    return replacement if n is field else super().visit(n)
            code=ast.unparse(Rewrite().visit(altered))
            if code in seen:continue
            seen.add(code)
            yield dict(code=code,kind=kind,line=original.lineno,a=original.col_offset,b=original.end_col_offset,new=new)


def evaluate(programs,name,inputs):
    batches,_=lab.execute(programs,name,[[v]for v in inputs],mode="exact")
    return [[x["value"] if x.get("ran")and type(x["value"])is str else None for x in b.results]for b in batches]


def investigate(text,read_file):
    laws=extract(text)
    if len(laws)!=1:return dict(status="need a single anchored relation")
    law=laws[0]
    path,source,fn=resolve(law,read_file)
    original=ast.unparse(fn)
    report=dict(law=asdict(law),path=path,source=key(source),equations=["F(x) = y","F(F(x)) = F(x)"])
    witness=[law.seed,law.wanted]
    base=evaluate([original],law.name,witness)[0]
    report["before"]=base
    if base!=[law.wanted,law.observed]:return dict(report,status="reported failure did not reproduce")
    # Keep other calls equivalent to the accepted call. This is a hypothesis, never a new user label.
    seeds=[law.seed.upper(),law.seed.lower(),law.seed.swapcase(),law.seed.title()]
    starts=list(dict.fromkeys([law.seed]+seeds))
    baseline=evaluate([original],law.name,starts)[0]
    group=[x for x,y in zip(starts,baseline)if y==law.wanted]
    def variant(s,n):
        return "".join(chr(ord("a")+(ord(c)-ord("a")+n)%26) if "a"<=c<="z" else c for c in s)
    variants=list(dict.fromkeys(variant(law.seed,n)for n in range(1,13)))
    old=evaluate([original],law.name,variants)[0]
    extra=[(x,y)for x,y in zip(variants,old)if y is not None and x!=y]
    anchors=group+[x for x,y in extra]
    targets=[law.wanted]*len(group)+[y for x,y in extra]
    require(len(set(targets))>1,"No diverse outcome to reject a constant response")
    examples=dict(zip(anchors,targets))
    for y in targets:
        require(y not in examples or examples[y]==y,"Conflicting derived expectations")
        examples[y]=y
    stages=[]
    options=list(edits(fn))
    winners=[]
    for family in ("omit","substitute"):
        selected=[v for v in options if v["kind"]==family]
        if not selected:continue
        outputs=evaluate([v["code"]for v in selected],law.name,list(examples))
        winners=[v for v,out in zip(selected,outputs)if out==list(examples.values())]
        stages.append(dict(family=family,proposed=len(selected),fitting=len(winners)))
        if winners:break
    report.update(stages=stages,anchors=len(group),probes=len(examples),inferred=list(examples.items()))
    if not winners:return dict(report,status="no surviving candidate")
    # Prefer the smallest behavioral change on additional unlabeled inputs.
    probes=list(dict.fromkeys([law.seed+s+law.seed for s in sorted(set(law.seed+law.wanted)) if not s.isalnum()]+
                              [law.seed[:i]for i in range(len(law.seed))]+[law.seed,law.wanted]))
    outputs=evaluate([original]+[v["code"]for v in winners],law.name,probes)
    report["disagreements"]=[x for j,x in enumerate(probes)if len({tuple(o[j:j+1])for o in outputs[1:]})>1]
    viable=[]
    for v,out in zip(winners,outputs[1:]):
        if len(out)==len(probes)and None not in out:
            score=sum(a!=b for a,b in zip(out,outputs[0]))
            viable.append((score,len(v["code"]),v["line"],v["a"],v))
    if not viable:return dict(report,status="failed probes")
    v=min(viable,key=lambda x:x[:-1])[-1]
    lines=source.splitlines(keepends=True)
    raw=lines[v["line"]-1].encode()
    lines[v["line"]-1]=(raw[:v["a"]]+v["new"].encode()+raw[v["b"]:]).decode()
    changed="".join(lines)
    check=next(f for f in ast.parse(changed).body if getattr(f,"name",None)==law.name)
    require(ast.unparse(check)==v["code"],"Source and candidate differ")
    patch="".join(difflib.unified_diff(source.splitlines(True),lines,"a/"+path,"b/"+path))
    return dict(report,status="ambiguous preview"if report["disagreements"]else "bounded preview",
                code=v["code"],patch=patch,revision=key(changed),edit=v["kind"])
