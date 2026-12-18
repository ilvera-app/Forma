"""A report is the only external description of intent. Generate and challenge probes on the parent."""
from .field_read import calls
from .field_think import normalize,judge,execute,controls,vary
from .field_checks import semantic
from intent_core.agent import quality
from intent_core.readout import arrange,repository,clean
from intent_core.guest import validate
from intent_core.algebra import make
import ast,itertools,re,collections

def fragments(text,files):
    idx=repository(files)
    seen=set()
    try:
        for q in calls(text,files):
            if semantic(q)not in seen:
                seen.add(semantic(q))
                yield q
    except Exception:pass
    # Salvage executable lines in mixed transcript/traceback blocks.
    history=[]
    expected=re.findall(r"(?im)(?:should (?:be|return)|expected(?: output)?|should give)\s*[:=]?\s*[\x60]?([^\x60\n]{1,100})",text)
    literal=[]
    for s in expected:
        try:literal.append(ast.literal_eval(s.strip()))
        except Exception:pass
    for line in clean(text).splitlines():
        raw=re.sub(r"^(>>>|\.\.\.|In \[\d+\]:)\s*","",line.strip())
        for s in [raw.strip("\x60 ")] + re.findall(r"\x60([^\x60]+)\x60",raw):
            try:stmt=ast.parse(s).body
            except Exception:continue
            for n in stmt:
                if isinstance(n,(ast.Import,ast.ImportFrom)):history.append(n);continue
                if isinstance(n,ast.Assert):expr=n.test
                elif isinstance(n,(ast.Assign,ast.Expr)):expr=n.value
                else:continue
                if isinstance(expr,ast.Call)and getattr(expr.func,"id","")=="print"and len(expr.args)==1:expr=expr.args[0]
                try:
                    if not any(isinstance(v,ast.Call)for v in ast.walk(expr)):continue
                    setup=arrange(history,expr,idx)
                    options=[("predicate",True,95)]if isinstance(n,ast.Assert)else [("completes","*",21)]
                    if len(literal)==1:options.append(("equal",literal[0],60))
                    for op,w,weight in options:
                        q=make(setup,ast.unparse(expr),op,w,0,weight,"report fragment")
                        validate(q["setup"],q["expr"],idx[0])
                        if semantic(q)not in seen:
                            seen.add(semantic(q))
                            yield q
                except Exception:pass
                if isinstance(n,ast.Assign):history.append(n)
def observe(files,plans,track=True):
    if not plans:return []
    try:
        reply=execute(files,plans,track=track)
        if reply:return reply[0]
    except Exception:pass
    if len(plans)<=5:return [None]*len(plans)
    mid=len(plans)//2
    return observe(files,plans[:mid],track)+observe(files,plans[mid:],track)

def infer(files,text):
    plans=list(itertools.islice(fragments(text,files),50))
    execution=observe(files,plans)
    ranking=[]
    def record(p,o):
        if not normalize(o)or not o["lines"]or judge(p,o)!="fail"or p["op"]=="exclude":return
        try:score=quality(text,p,o)
        except Exception:score=p["weight"]*10
        ranking.append((score,p,o))
    for p,o in zip(plans,execution):record(p,o)
    if not ranking:
        # Contrast a local intervention with successful observations of the same call.
        for p,o in [(p,o)for p,o in zip(plans,execution)if normalize(o)and o["phase"]=="value"][:2]:
            try:neighbors=list(itertools.islice(vary(p),10))
            except Exception:continue
            trials=observe(files,neighbors)
            count=sum(bool(normalize(t)and t["phase"]=="value"and t["kind"]==o["kind"])for t in trials)
            failed=[(q,t)for q,t in zip(neighbors,trials)if normalize(t)and t.get("error")in ["IndexError","TypeError","ValueError","OverflowError","ZeroDivisionError"]]
            if count>=4 and len(failed)==1:
                q,t=failed[0]
                record(dict(q,op="completes",want=t["error"],weight=10,reason="counterexample"),t)
    stats=dict(plans=len(plans),ran=bool(any(r and r["hit"]for r in execution)),candidates=len(ranking))
    for _,p,o in sorted(ranking,key=lambda x:-x[0])[:3]:
        try:other=controls(files,p,18)
        except Exception:other=[]
        result=observe(files,[p]+other)
        if normalize(result[0])!=normalize(o):continue
        support=[dict(test=a,observed=normalize(b),lines=b["lines"])for a,b in zip(other,result[1:])if normalize(b)and judge(a,b)=="pass"]
        return dict(stats=stats,test=p,baseline=o,controls=support[:10])
    return dict(stats=stats)
