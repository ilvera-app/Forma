"""Observe only the project before the reported change."""
from .field_lab import *
from intent_core.readout import repository,events,clean
from intent_core.algebra import make,semantic
from intent_core.hypotheses import positive_literals
import re,itertools

def calls(brief,files):
    index=repository(files)
    exports=index[1]
    ctx=clean(brief)
    old=proposals(ctx,files)
    streams=list(events(ctx,index))
    for e in streams:
        if e.is_assert or not isinstance(ast.parse(e.expr,mode="eval").body,ast.Call):continue
        old.append(make(e.setup,e.expr,"completes","*",e.index,25,"inferred totality"))
    # Recognize expectations that are visible in a report but lack a full Python snippet.
    for e in list(old):
        expr=ast.parse(e["expr"],mode="eval").body
        if isinstance(expr,ast.Call)and isinstance(expr.func,ast.Name):
            n=expr.func.id
            if n in exports and ("import "+n)in e["setup"] and exports[n].split(".")[0]in index[0]:
                setup=e["setup"]+"\nfrom "+exports[n]+" import "+n
                old.append(dict(e,setup=setup))
    texts=[]
    for m in re.finditer(r"(?im)\b(?:expected|should (?:be|return|give)|instead of|correct(?: result)?|want)(?:\s+output)?\s*[:=]?\s*[\x60'\"]([^\n\x60'\"]{1,100})[\x60'\"]",ctx):
        if m[0].lower().startswith("instead of"):continue
        texts.append(m[1])
    if len(set(texts))==1:
        for e in list(old):
            if e["op"]in ("completes","exclude"):
                old.append(dict(e,op="equal",want=repr(texts[0]),weight=58,reason="marked desired text"))
    seen=set()
    for p in sorted(old,key=lambda z:-z["weight"]):
        if p["reason"]=="literal baseline only":continue
        try:validate(p["setup"],p["expr"],index[0])
        except Exception:continue
        if semantic(p)in seen:continue
        seen.add(semantic(p))
        yield p

def read_task(i):
    warnings.simplefilter("ignore")
    row=tasks()[i]
    file=BASE/"observations"/f"{i:04}.json"
    if file.exists():return read(file)["stats"]
    result=[]
    stats=Counter(n=1)
    try:
        files=project(row)
        plans=list(itertools.islice(calls(row["brief"],files),40))
        if plans:
            stats["parsed"]=1
            reply=execute(files,plans,track=True)
            if not reply:stats["limit"]=1
            for p,r in zip(plans,reply[0]if reply else []):
                if r.get("hit"):stats["ran"]=1
                status=judge(p,r)
                if status=="fail":stats["fail"]=1
                result.append(dict(p=p,r=r,status=status))
    except Exception as e:stats[type(e).__name__]=1
    seal(file,dict(uid=row["uid"],stats=stats,rows=result))
    return stats

if __name__=="__main__":
    with ProcessPoolExecutor(5)as pool:
        a=Counter()
        for v in pool.map(read_task,range(len(tasks()))):a.update(v)
    print(a)
