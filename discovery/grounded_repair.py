"""Experimental opt-in issue repair. Use grounded expectations and replay before accepting."""
import ast,collections,re,textwrap,itertools
from . import inquest as research
from .repo_context import context
from .role_space import Roles,vectors
from .issue_inference import observe,judge,normalize,repository,validate,controls
from .field_think import outcomes
from forma.paths import STATE,sha,read,require
from intent_core.algebra import make

def trusted(p):
    # A global mention of an exception or an isolated quoted word is not a local contract.
    return p["reason"]in {"explicit assertion","expected transcript","direct example",
        "explicit raises context","inline expectation","conditional relation","expected predicate"}

def relations(files,text):
    """Match adjacent contrastive examples in a common scope using their shared inputs."""
    allowed=repository(files)[0]
    for block in re.findall(r"(?ms)^[~\x60]{3,}[^\n]*\n(.*?)^[~\x60]{3,}",text.replace("\r",""))[:12]:
        try:body=ast.parse(textwrap.dedent(block)).body
        except Exception:continue
        history=[]
        prior=None
        for n in body:
            if isinstance(n,(ast.Import,ast.ImportFrom,ast.Assign,ast.AnnAssign)):
                history.append(n)
                prior=None
                continue
            if not isinstance(n,ast.Expr)or not isinstance(n.value,ast.Call):continue
            call=n.value
            if getattr(call.func,"id","")!="print"or len(call.args)!=1:continue
            x=call.args[0]
            if prior is not None and ast.unparse(prior)!=ast.unparse(x):
                refs=lambda expr:{t.id for t in ast.walk(expr)if isinstance(t,ast.Name)}
                args=lambda expr:{repr(t.value)for t in ast.walk(expr)if isinstance(t,ast.Constant)}
                if (refs(x)&refs(prior)or args(x)&args(prior))and any(isinstance(v,ast.Call)for v in ast.walk(x)):
                    try:
                        setup=ast.unparse(ast.Module(history,[]))
                        p=make(setup,ast.unparse(x)+" == "+ast.unparse(prior),"same",True,0,50,"paired comparison")
                        validate(p["setup"],p["expr"],allowed)
                        yield p
                    except Exception:pass
            prior=x

def intake(files,text):
    p=research.intake(files,text)
    if "test"in p:
        p["claims"]=[v for v in p["claims"]if trusted(v)]
        if p["test"]["reason"]!="project extrapolation":return p
        # A regularity across examples alone is too weak to assert a bug.
        p=dict(stats=p["stats"])
    trials=list(itertools.islice(relations(files,text),12))
    p["stats"]["plans"]+=len(trials)
    for q,r in zip(trials,observe(files,trials)):
        if not r or not r["hit"]:continue
        p["stats"]["ran"]=True
        if judge(q,r)!="fail"or not normalize(r)or normalize(observe(files,[q])[0])!=normalize(r):continue
        try:extra=controls(files,q,16)
        except Exception:extra=[]
        keep=[dict(test=u,observed=normalize(v),lines=v["lines"])for u,v in zip(extra,observe(files,extra))
              if normalize(v)and judge(u,v)=="pass"]
        p.update(test=q,goal=q,baseline=r,claims=[],controls=keep[:10])
        break
    return p

def rank_roles(files,packet,edits):
    """Keep structural priors. Learn the tie-break inside traced functions."""
    folder=STATE/"inquest-v1"
    path=folder/"roles-2126.json"
    require(sha(path)==read(folder/"roles.json")[-1]["model"],"role checkpoint")
    net=Roles.restore(read(path))
    groups=collections.defaultdict(list)
    for i,e in enumerate(edits):
        if "lo"in e:groups[e["edit"][0]].append(i)
    order=list(range(len(edits)))
    for path,ids in groups.items():
        src=files[path]
        lines=src.splitlines(keepends=True)
        offsets=[0]
        for line in lines:offsets.append(offsets[-1]+len(line))
        tree=ast.parse(src)
        for f in ast.walk(tree):
            if not isinstance(f,ast.FunctionDef):continue
            members=[i for i in ids if f.lineno<=edits[i]["line"]<=f.end_lineno]
            if len(members)<2:continue
            start=offsets[f.lineno-1]
            code="if True:\n"+"".join(lines[f.lineno-1:f.end_lineno])if f.col_offset else "".join(lines[f.lineno-1:f.end_lineno])
            delta=(len("if True:\n")if f.col_offset else 0)-start
            actions=[dict(edits[i],lo=edits[i]["lo"]+delta,hi=edits[i]["hi"]+delta)for i in members]
            lineset=[[n for k,n in q["lines"]if k==path]for q in [packet["baseline"]]+packet["controls"]]
            scores=net.score(list(vectors(code,([0]+[1]*len(packet["controls"]),lineset),actions)))
            for i,j in zip(members,sorted(range(len(members)),key=lambda j:j*.05-scores[j])):order[i]=members[j]
            ids=[j for j in ids if j not in members]
    return [edits[j]for j in order]

def experiment(files,text,budget=96):
    with context():
        p=intake(files,text)
        if "test"not in p:return p,dict(arms={},trace={})
        packet=dict(p,source=files)
        edits=rank_roles(files,p,research.pool(packet,text,budget*2))[:budget]
        result=research.select(packet,edits)
        # Re-run only the selected repair in a new guest to rule out order effects.
        arm=result["arms"]["active"]
        if arm["edit"]:
            suite=[p["goal"]]+p["claims"]+[c["test"]for c in p["controls"]]
            out=outcomes(files,suite,[arm])[0]
            n=1+len(p["claims"])
            if not out or len(out)!=len(suite)or any(judge(q,r)!="pass"for q,r in zip(suite[:n],out[:n]))or any(
                normalize(v)!=c["observed"]for v,c in zip(out[n:],p["controls"])):
                arm.update(edit=None,op=None)
        return p,result
