"""Build falsifiable expectations from a report, parent examples and counterfactual execution."""
from .issue_inference import *
from .issue_analogy import strengthen
from .field_checks import claims
from intent_core.project import modules
from intent_core.readout import uses
import copy,textwrap

def fields(text):
    """Literal evidence from prose and fenced examples. Never run text on the host."""
    raw=clean(text)
    blocks=re.findall(r"(?ms)^[~\x60]{3,}[^\n]*\n(.*?)^[~\x60]{3,}",raw)
    blocks+=re.findall(r"\x60([^\n\x60]{1,500})\x60",raw)
    quoted=re.findall(r"""(?:"[^"\n]{1,120}"|'[^'\n]{1,120}')""",raw)
    values=[]
    for s in (blocks+quoted)[:80]:
        try:
            t=ast.parse(textwrap.dedent(s).strip())
            for n in ast.walk(t):
                if isinstance(n,ast.Constant)and type(n.value)in [int,str,float,bool] and len(repr(n.value))<=180:
                    values.append(n.value)
        except Exception:continue
    return list(dict.fromkeys(values))[:12]

def harvest(files,text):
    idx=repository(files)
    words=set(re.findall(r"\b\w+\b",text))
    literals=fields(text)
    reported=set(re.findall(r"\b[A-Za-z_]\w*(?:Error|Exception)\b",text))
    symbols={s for s in words if s in idx[1]and len(s)>2}
    # Search tests and executable docs using overlap with function names and traceback tokens.
    def relevant(p):
        refs=set(re.findall(r"\b\w+\b",p["expr"]))
        return 4*len(refs&symbols)+len({s for s in refs&words if len(s)>3})
    if not literals or not symbols:return []
    examples=[]
    try:
        for p in claims(files):
            if relevant(p)>3:examples.append(p)
            if len(examples)>=160:break
    except Exception:pass
    output=[]
    for q in sorted(examples,key=lambda p:-relevant(p))[:6]:
        if q["op"]!="equal":continue
        expr=ast.parse(q["expr"],mode="eval")
        for node in ast.walk(expr):
            if not isinstance(node,ast.Constant):continue
            old=node.value
            for value in literals:
                if type(value)!=type(old)or value==old:continue
                node.value=value
                arg=ast.unparse(expr)
                node.value=old
                p=dict(q,op="completes",want="*",weight=15,expr=arg,reason="adapted project example")
                output.append(strengthen(text,p))
                if len(output)>=16:return output
    return output

def additions(text,files):
    idx=repository(files)
    code=clean(text)
    inline=re.findall(r"\x60([^\x60\n]+)\x60",code)
    blocks=re.findall(r"(?ms)^[~\x60]{3,}[^\n]*\n(.*?)^[~\x60]{3,}",code)
    modules0=modules(files)
    byleaf=collections.defaultdict(list)
    for module in modules0:byleaf[module.split(".")[-1]].append(module)
    for block in (blocks+inline)[:60]:
        try:body=ast.parse(textwrap.dedent(re.sub(r"(?m)^\s*(?:>>>|\.\.\.) ", "",block)).strip()).body
        except Exception:continue
        st=[]
        for n in body:
            try:
                expr=n.test if isinstance(n,ast.Assert)else getattr(n,"value",None)
                if not isinstance(expr,ast.expr):continue
                if isinstance(expr,ast.Call)and getattr(expr.func,"id","")=="print"and len(expr.args)==1:expr=expr.args[0]
                if not any(isinstance(v,(ast.Call,ast.Subscript,ast.Compare))for v in ast.walk(expr)):continue
                setup=arrange(st,expr,idx)
                for name in sorted(uses(expr)):
                    if len(byleaf[name])==1 and name not in idx[0]and name not in setup:
                        setup+="\nimport "+byleaf[name][0]+" as "+name
                op,w=("predicate",True)if isinstance(n,ast.Assert)else ("completes","*")
                q=strengthen(text,make(setup,ast.unparse(expr),op,w,0,85 if op=="predicate"else 32,"expression from report"))
                validate(q["setup"],q["expr"],idx[0])
                yield q
            except Exception:continue
            finally:
                if isinstance(n,(ast.Assign,ast.Import,ast.ImportFrom,ast.ClassDef,ast.FunctionDef,ast.AnnAssign)):st.append(n)
    yield from harvest(files,text)

def probe(files,text):
    plans=[]
    allowed=repository(files)[0]
    seen=set()
    for source in [fragments(text,files),additions(text,files)]:
        try:
            for p in itertools.islice(source,44):
                p=strengthen(text,p)
                if semantic(p)in seen:continue
                validate(p["setup"],p["expr"],allowed)
                seen.add(semantic(p))
                plans.append(p)
        except Exception:pass
    outputs=observe(files,plans)
    goals=[]
    cases=[]
    for p,o in zip(plans,outputs):
        if not normalize(o)or not o["lines"]:continue
        if judge(p,o)=="fail":
            if p["op"]=="exclude":continue
            if p["reason"]=="adapted project example"and p["op"]=="completes"and o.get("error","?")not in text:continue
            try:score=quality(text,p,o)
            except Exception:score=p["weight"]*10
            goals.append((score,p,o))
        elif judge(p,o)=="pass"and o["phase"]=="value":cases.append((p,o))
    stats=dict(plans=len(plans),ran=bool(any(r and r["hit"]for r in outputs)),candidates=len(goals))
    # Identify disagreements and compare against successful observations before selecting a trial.
    for _,p,o in sorted(goals,key=lambda v:-v[0])[:3]:
        try:near=controls(files,p,18)
        except Exception:near=[]
        response=observe(files,[p]+near)
        if normalize(response[0])!=normalize(o):continue
        selected=[]
        used={(p["setup"],p["expr"])}
        for q,t in list(zip(near,response[1:]))+cases:
            k=(q["setup"],q["expr"])
            if k in used or not normalize(t)or judge(q,t)!="pass":continue
            used.add(k)
            selected.append(dict(test=q,observed=normalize(t),lines=t["lines"]))
        return dict(stats=stats,test=p,baseline=o,controls=selected[:10])
    return dict(stats=stats)
