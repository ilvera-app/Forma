"""One episode from a parent snapshot. Carry abstract edits and empirical evidence, never answers."""
from .field_edits import *
from .field_checks import controls
from intent_core.algebra import literal_value
from intent_core.guest import validate
import copy

def signals(i):
    return read(BASE/"observations"/f"{i:04}.json")["rows"]

def normalize(row):
    if not row or not row.get("hit"):return None
    if row["phase"]=="value":
        if row.get("kind")not in {"int","float","str","bool","tuple","list","dict","NoneType","bytes"}:return None
        if len(row["representation"])>=3400 or re.search(" at 0x[a-f0-9]+",row["representation"]):return None
        return ["value",row["kind"],row["representation"]]
    if row["phase"]=="observe":return ["error",row["error"]]

def vary(p):
    t=ast.parse(p["expr"],mode="eval")
    for n in ast.walk(t):
        if not isinstance(n,ast.Constant):continue
        v=n.value
        if type(v)is int and abs(v)<1000000000:vs=[v-1,v+1,0,1,2,-1,v+2]
        elif type(v)is str and 0<len(v)<100:
            vs=[v.strip(),v+" ",v[:-1],v[1:],v.lower(),v.upper(),v+v[-1],v[:-1]+"1",v[:-1]+"0"]
        else:continue
        for a in dict.fromkeys(vs):
            if a==v:continue
            n.value=a
            expr=ast.unparse(t)
            n.value=v
            yield dict(p,expr=expr)

def tests(files,p):
    try:v=controls(files,p,12)
    except Exception:v=[]
    names=roots(modules(files))
    picked=[]
    for q in itertools.chain(v,itertools.islice(vary(p),10)):
        try:validate(q["setup"],q["expr"],names)
        except Exception:continue
        picked.append(q)
    return picked

def simplify(c):
    return dict(setup=c["setup"],expr=c["expr"],op=c["op"],want=c["want"],reason=c["reason"])

def base(i):
    warnings.simplefilter("ignore")
    f=BASE/"episodes"/f"{i:04}.json"
    if f.exists():return read(f)
    files=project(tasks()[i])
    ss=signals(i)
    ranked=[s for s in ss if s["status"]=="fail"and s["p"]["op"]!="exclude"and normalize(s["r"])and s["r"]["lines"]]
    ranked.sort(key=lambda t:(-t["p"]["weight"],len(t["p"]["expr"])))
    sample=None
    for s in ranked[:3]:
        p=s["p"]
        suite=tests(files,p)
        results=execute(files,[p]+suite)
        if not results or normalize(results[0][0])!=normalize(s["r"]):continue
        good=[]
        for q,o in zip(suite,results[0][1:]):
            if normalize(o)and o["phase"]=="value"and ("path"not in q or judge(q,o)=="pass"):
                good.append(dict(test=simplify(q),observed=normalize(o),origin="project"if "path"in q else "neighbor"))
        sample=dict(test=simplify(p),old=normalize(s["r"]),controls=good,index=ss.index(s))
        break
    if sample is None:
        # A report need not label a failing call. Find an isolated violation of
        # the output type inferred from nearby successful calls, if one exists.
        pool=[s for s in ss if s["r"].get("phase")=="value"and normalize(s["r"])and s["p"]["op"]=="completes"]
        if pool:
            p=pool[0]["p"]
            probes=list(itertools.islice(vary(p),10))
            if probes:
                z=execute(files,probes,track=True)
                if z:
                    typical=[(q,r)for q,r in zip(probes,z[0])if normalize(r)and r.get("kind")==pool[0]["r"]["kind"]]
                    broken=[(q,r)for q,r in zip(probes,z[0])if normalize(r)and r.get("error")in ("ValueError","TypeError","IndexError","ZeroDivisionError","OverflowError")]
                    if len(typical)>=4 and len(broken)==1:
                        q,r=broken[0]
                        q=dict(q,reason="inferred neighborhood violation")
                        good=[dict(test=simplify(a),observed=normalize(b),origin="neighbor")for a,b in typical]
                        sample=dict(test=simplify(q),old=normalize(r),controls=good,index=-1,derived=dict(p=q,r=r))
    result=dict(sample=sample,templates=corpus(files).most_common(24))
    seal(f,result)
    return result

def empty():return dict(forms={},credit={},seen=0)
def context(s):
    return s["old"][1]if s["old"][0]=="error"else "output_"+s["old"][1]
def reward(memory,ctx,op):
    total=0.
    for k in ("*",ctx):
        good,bad=memory["credit"].get(k+"|"+op,[0,0])
        total+=2.5*(good-bad)/(2+good+bad)
    return total

def update(memory,packet,trace):
    memory=copy.deepcopy(memory)
    memory["seen"]+=1
    for form,n in packet["templates"]:
        memory["forms"][form]=memory["forms"].get(form,0)+min(5,n)
    for result in trace:
        for ctx in ("*",context(packet["sample"])):
            good=result["useful"]
            counts=memory["credit"].setdefault(ctx+"|"+result["op"],[0,0])
            counts[0 if good else 1]+=1
    return memory

def rank_edits(i,files,packet,memory):
    sample=packet["sample"]
    if not sample:return []
    example=sample["derived"]if sample["index"]<0 else signals(i)[sample["index"]]
    learned=Counter(memory["forms"])
    prior=dict(packet["templates"])
    forms=list(dict.fromkeys(BASIC+[w for w,n in learned.most_common(24)]+list(prior)))
    edits=candidates(files,example,forms)
    ctx=context(sample)
    groups=collections.defaultdict(list)
    for e in edits:
        op=e["op"]
        score=e["score"]+reward(memory,ctx,op)+.28*math.log(1+prior.get(op,0))+.16*math.log(1+learned[op])
        groups[op].append((score,e))
    # Diversify the search before evaluating a second change of the same kind.
    pairs=[(s-1.6*math.log(1+j),e)for group in groups.values()for j,(s,e)in enumerate(group)]
    return [v for _,v in sorted(pairs,key=lambda t:(-t[0],t[1]["edit"]))]

def outcomes(files,plans,edits):
    if not edits:return []
    try:reply=execute(files,plans,[x["edit"]for x in edits])
    except (ValueError,TypeError,SyntaxError,RecursionError):reply=[]
    if reply:return reply
    if len(edits)<=4:return [None]*len(edits)
    mid=len(edits)//2
    return outcomes(files,plans,edits[:mid])+outcomes(files,plans,edits[mid:])

def choose(files,packet,ranked,cache):
    s=packet.get("sample")
    if not s:return dict(trace=[],proposal=None)
    p=s["test"]
    trace=[]
    positives=[]
    for j in range(0,len(ranked),12):
        batch=ranked[j:j+12]
        pending=[e for e in batch if key(e["edit"])not in cache]
        for e,v in zip(pending,outcomes(files,[p],pending)):
            cache[key(e["edit"])]=v[0]if v else None
        for e in batch:
            r=cache[key(e["edit"])]
            new=normalize(r)
            valid=bool(new and judge(p,r)=="pass"and new!=s["old"]and
                        any(path==e["edit"][0]for path,_ in r["hit"]))
            if valid and p["op"]=="completes":
                types=Counter(a["observed"][1]for a in s["controls"]if a["origin"]=="neighbor")
                if new[1]=="NoneType"or (types and new[1]!=types.most_common(1)[0][0]):valid=False
            trace.append(dict(op=e["op"],useful=valid,changed=bool(new and new!=s["old"]),digest=key(e["edit"])))
            if valid:positives.append((e,new))
        if len(positives)>=4:break
    for e,v in positives[:6]:
        suite=[p]+[a["test"]for a in s["controls"]]
        answer=outcomes(files,suite,[e])[0]
        if not answer or normalize(answer[0])!=v:continue
        if any((normalize(q)!=c["observed"] if c["origin"]=="project" else (normalize(q)or [])[:2]!=c["observed"][:2])for q,c in zip(answer[1:],s["controls"])):continue
        if not s["controls"]and p["op"]=="completes":continue
        return dict(proposal=dict(edit=e["edit"],op=e["op"],result=v),trace=trace)
    return dict(proposal=None,trace=trace)

if __name__=="__main__":
    with ProcessPoolExecutor(5)as pool:
        out=list(pool.map(base,range(len(tasks()))))
    print(Counter(s["sample"]["test"]["reason"]for s in out if s["sample"]))
