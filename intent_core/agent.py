"""A predictor receives issue text and exactly one pre-change repository snapshot."""
import warnings,json,sys,time,ast,base64,re
from .project import *
from .hypotheses import proposals
from .algebra import *
from .guest import run
from .readout import ERROR,clean
from forma.intent import public_examples


def observe(files,plans):
    keys={}
    for p in plans:keys.setdefault((p["setup"],p["expr"]),p)
    a=list(keys.values())
    if not a:return [],"no probes"
    values,status=run(files,a)
    if status!="ok"or len(values)!=len(a):return [None]*len(plans),status
    got=dict(zip(keys,values))
    return [got[p["setup"],p["expr"]]for p in plans],status


def grounded(text,p,out):
    if not out:return False
    if out.get("error"):return out["error"]in text
    values=[out.get("representation",""),out.get("display","")]
    return any(3<=len(x)<1500 and x in text for x in values)


def quality(text,p,out):
    score=p["weight"]*10
    tree=ast.parse(p["expr"],mode="eval")
    score+=15*min(4,len(ast.parse(p["setup"]).body))
    score+=60*int(grounded(text,p,out))
    if p["op"]=="raises"and isinstance(tree.body,ast.Subscript):score+=30
    if p["op"]=="equal"and out and out["phase"]=="value":
        try:
            expected=ast.literal_eval(p["want"])
            if type(expected).__name__==out["kind"]:score+=60
            else:score-=130
        except (ValueError,SyntaxError):pass
    if p["reason"]in ("requested representation","requested alternatives","single stated expected value"):
        # Link local expectations to the nearest observation, favoring the end of the dataflow.
        score+=30*min(3,p["setup"].count("="))
    return score


def select(text,plans,outputs):
    scores=[]
    for i,(p,out)in enumerate(zip(plans,outputs)):
        if judge(p,out)!="fail"or p["reason"]=="literal baseline only":continue
        quality0=quality(text,p,out)
        scores.append((i,quality0,quality0+p["salience"]//5,key(semantic(p))))
    def choose(idx,subset):
        return max(subset,key=lambda s:(s[idx],s[-1]))[0]if subset else None
    ids=dict(first=min(scores,key=lambda a:(plans[a[0]]["origin"],a[-1]))[0]if scores else None,structural=choose(1,scores),combined=choose(2,scores),
             assertion=choose(1,[v for v in scores if plans[v[0]]["reason"]=="explicit assertion"]))
    return ids


def solve(brief,files):
    start=time.perf_counter()
    brief=clean(brief)
    plans=proposals(brief,files)
    payload=encoded(plans)
    recovered=decode(payload)
    require([semantic(p)for p in plans]==[semantic(p)for p in recovered],"Irreversible intent encoding")
    raw=[dict(zip(("setup","expr","op","want"),semantic(p)))for p in plans]
    values,status=observe(files,recovered)
    selected=select(brief,plans,values)
    from .conflict import conflicts
    contradictory=conflicts(plans)
    if contradictory:
        selected["combined"]=None
        selected["structural"]=None
        status="conflicting requirements"
    matches=[]
    for _,(name,args,y)in public_examples(brief):
        target=f"{name}("+", ".join(repr(x)for x in args)+")"
        try:
            target=normalize(target)
            literal=normalize(f"{target} == {y!r}")
            for j,plan in enumerate(plans):
                if judge(plan,values[j])!="fail":continue
                if (plan["op"]=="equal" and plan["expr"]==target and plan["want"]==repr(y))or (plan["op"]=="predicate" and plan["expr"]==literal):
                    matches.append(j)
        except (ValueError,SyntaxError):continue
    selected["literal"]=matches[0]if matches else None
    audit=[]
    for p,x in zip(plans,values):
        audit.append(dict(reason=p["reason"],source=p["origin"],prior=p["salience"],weight=p["weight"],
                evidence=key(x),verdict=judge(p,x),phase=x.get("phase")if x else "none",error=x.get("error") if x else None))
    actual=[]
    for i in sorted(set(j for j in selected.values()if j is not None)):
        actual.append(dict(index=i,base=values[i]))
    return dict(observed=key(brief),graph=base64.b64encode(payload).decode(),raw=len(canonical(raw)),
         compressed_json=len(zlib.compress(canonical(raw),9)),bytes=len(payload),n=len(plans),
         literal=len(list(public_examples(brief))),conflicts=contradictory,audit=audit,selected=selected,status=status,actual=actual,
         semantic=key(raw),elapsed=time.perf_counter()-start)


def execute(uid,tag="dev"):
    data,pin=corpus(tag)
    row=next(t for t in data if t["uid"]==uid)
    files=tree(row,STORE/"public",pin["stores"][row["repo"]][0])
    return solve(row["brief"],files)


if __name__=="__main__":
    warnings.simplefilter("ignore")
    for line in sys.stdin.buffer:
        job=json.loads(line)
        try:
            # Base objects are delivered by the owner. Never open a future revision.
            response=solve(job["brief"],job["files"])
            out=canonical(response)
        except Exception as e:out=canonical(dict(status="worker error",error=type(e).__name__+" "+str(e)[:160]))
        sys.stdout.buffer.write(out+b"\n")
        sys.stdout.buffer.flush()
