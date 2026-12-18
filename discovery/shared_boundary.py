"""Development follow-up. Infer shared conversion boundaries from caller structure."""
import ast,collections,re
from .field_edits import offsets,bounds
from .issue_inference import normalize,judge
from .field_think import outcomes
from .repo_context import context

def ungrounded(text,p):
    """Mark a claim if its transcript contains an unsupported prior state mutation."""
    if p.get("reason")!="expected transcript":return False
    for block in re.findall(r"(?ms)^[~\x60]{3,}[^\n]*\n(.*?)^[~\x60]{3,}",text.replace("\r","")):
        bad=False
        for line in block.splitlines():
            if line.strip().startswith(">>>"):
                try:stmt=ast.parse(line.strip()[3:].strip()).body[0]
                except Exception:continue
                if isinstance(stmt,ast.Delete):bad=True
            elif bad and line.strip()==p["want"]:return True
    return False

def shared(files,p):
    trace=collections.defaultdict(set)
    for path,line in p["baseline"]["lines"]:trace[path].add(line)
    values=[n.value for n in ast.walk(ast.parse(p["test"]["expr"]))if isinstance(n,ast.Constant)]
    for path,hit in trace.items():
        src=files[path]
        tree=ast.parse(src)
        pos=offsets(src)
        for cls in ast.walk(tree):
            if not isinstance(cls,ast.ClassDef):continue
            funcs={v.name:v for v in cls.body if isinstance(v,ast.FunctionDef)}
            users=collections.defaultdict(set)
            for name,f in funcs.items():
                for c in ast.walk(f):
                    if isinstance(c,ast.Call)and isinstance(c.func,ast.Attribute)and isinstance(c.func.value,ast.Name)and c.func.value.id=="self":
                        users[c.func.attr].add(name)
            for name,names in users.items():
                f=funcs.get(name)
                if not f or len(names)<3 or "__contains__"not in names or len(f.args.args)!=2:continue
                if not any(f.lineno<=k<=f.end_lineno for k in hit):continue
                if not any(isinstance(n,ast.Call)and getattr(n.func,"id","")=="super"for n in ast.walk(funcs["__contains__"])):continue
                param=f.args.args[1].arg
                body=f.body[int(ast.get_docstring(f)is not None):]
                if not body:continue
                at=bounds(src,pos,body[0])[0]
                sep=("\r\n"if "\r\n"in src else "\n")+" "*body[0].col_offset
                for kind in sorted({type(v).__name__ for v in values if type(v)in (str,int,bytes)}):
                    code=f"if isinstance({param}, {kind}) and super().__contains__({param}):"+sep+"    return "+param+sep
                    yield dict(edit=[path,at,at,code],op="preserve accepted input",uses=len(names))

def check(files,text,p):
    deferred=[q for q in p["claims"]if ungrounded(text,q)]
    anchors=[p["goal"]]+[q for q in p["claims"]if q not in deferred]
    suite=anchors+[c["test"]for c in p["controls"]]
    ideas=list(shared(files,p))[:8]
    with context():
        for idea,out in zip(ideas,outcomes(files,suite,ideas)):
            if not out or len(out)!=len(suite):continue
            if any(judge(q,r)!="pass"for q,r in zip(anchors,out)):continue
            if not all(normalize(v)==c["observed"]for v,c in zip(out[len(anchors):],p["controls"])):continue
            return dict(proposal=idea,checks=len(anchors),deferred=len(deferred),controls=len(p["controls"]))
    return dict(proposal=None,n=len(ideas),deferred=len(deferred))
