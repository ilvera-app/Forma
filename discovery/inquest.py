"""Infer falsifiable obligations, then challenge candidate edits inside the existing guest."""
import ast,copy,itertools,re,random,collections
import numpy as np
from .active_report import fields,claims
from .issue_inference import observe,controls,normalize,judge,semantic,repository,validate,fragments
from .repository_mind import diagnose
from .issue_analogy import strengthen,propose
from .value_repair import options
from .guard_transfer import schemas
from .growth_repairs import rank,catalogue
from .structural_growth import features,P
from .constrained_fit import Constrained
from .field_think import outcomes,vary
from forma.paths import sha,read,require,key

def holes(p):
    """Project examples that differ by a single scalar argument share a context."""
    if p["op"]!="equal":return
    try:
        tree=ast.parse(p["expr"],mode="eval")
        want=ast.literal_eval(p["want"])
    except Exception:return
    if not isinstance(tree.body,ast.Call):return
    for n in ast.walk(tree):
        if not isinstance(n,ast.Constant)or type(n.value)not in (int,str,float,bool):continue
        old=n.value
        n.value=Ellipsis
        skeleton=ast.unparse(tree)
        n.value=old
        if skeleton.count("...")==1:
            yield (p["setup"],skeleton,type(old)),(old,want)

def project_laws(files,text):
    """Infer a relation only with at least three consistent, distinct examples."""
    words=set(re.findall(r"\w+",text))
    literals=fields(text)
    if not literals:return
    groups=collections.defaultdict(list)
    for p in itertools.islice(claims(files),1800):
        if not any(w in words and len(w)>2 for w in re.findall(r"\w+",p["expr"])):continue
        for g,v in holes(p):groups[g].append(v)
    for (setup,form,kind),pairs in groups.items():
        seen={x for x,y in pairs}
        if len(seen)<3:continue
        for v in literals:
            if type(v)!=kind or v in seen:continue
            outputs={repr(y)for x,y in pairs}
            if len(outputs)==1:target=next(iter(outputs))
            elif all(type(y)==kind and x==y for x,y in pairs):target=repr(v)
            elif kind==int and all(type(y)==int for _,y in pairs)and len({y-x for x,y in pairs})==1:
                target=repr(v+pairs[0][1]-pairs[0][0])
            else:continue
            expr=ast.unparse(ast.parse(form.replace("...",repr(v)),mode="eval"))
            yield dict(setup=setup,expr=expr,op="equal",want=target,weight=30,origin=0,reason="project extrapolation",support=len(seen))

def assertions(files,text):
    allowed=repository(files)[0]
    seen=set()
    # Admit explicit expected results on the same line as the expression.
    from intent_core.readout import arrange,clean
    from intent_core.algebra import make
    idx=repository(files)
    history=[]
    for line in clean(text).splitlines():
        line=re.sub(r"^(>>>|\.\.\.)\s*","",line.strip()).strip("\x60 ")
        try:
            n=ast.parse(line).body[0]
            if isinstance(n,(ast.Import,ast.ImportFrom,ast.Assign)):history.append(n)
        except Exception:pass
        m=re.match(r"(.+?)\s*(?:#\s*|=>\s*)(?:expected(?: result)?|should (?:give|be|return)|want)\s*[:=]?\s*(.+)",line,re.I)
        if not m:continue
        try:
            expr=ast.parse(m[1].strip(),mode="eval").body
            p=make(arrange(history,expr,idx),ast.unparse(expr),"equal",ast.literal_eval(m[2].strip("\x60 ")),0,94,"inline expectation")
            validate(p["setup"],p["expr"],allowed)
            seen.add(semantic(p))
            yield p
        except Exception:continue
    for stream in (fragments(text,files),project_laws(files,text)):
        try:
            for p in itertools.islice(stream,64):
                if p["op"]not in ("equal","predicate","raises","same")or semantic(p)in seen:continue
                try:validate(p["setup"],p["expr"],allowed)
                except Exception:continue
                seen.add(semantic(p))
                yield p
        except Exception:continue

def intake(files,text):
    packet=diagnose(files,text)
    plans=sorted(assertions(files,text),key=lambda p:-p["weight"])[:24]
    stats=packet["stats"]
    stats["obligations"]=len(plans)
    stats["plans"]=max(stats["plans"],len(plans))
    obs=observe(files,plans)
    stats["ran"]|=any(bool(t and t["hit"])for t in obs)
    grounded=[(p,t)for p,t in zip(plans,obs)if normalize(t)and t["lines"]]
    if "test"not in packet:
        for p,t in grounded:
            if judge(p,t)!="fail"or normalize(observe(files,[p])[0])!=normalize(t):continue
            try:extra=controls(files,p,18)
            except Exception:extra=[]
            keep=[dict(test=u,observed=normalize(v),lines=v["lines"])for u,v in zip(extra,observe(files,extra))
                  if normalize(v)and judge(u,v)=="pass"]
            packet.update(test=p,baseline=t,controls=keep[:10])
            break
    if "test"in packet:
        goal=strengthen(text,packet["test"])
        same=[p for p,t in grounded if (p["setup"],p["expr"])==(goal["setup"],goal["expr"])and p["reason"]=="inline expectation"]
        if same and goal["op"]=="completes":goal=same[0]
        packet["goal"]=goal
        packet["claims"]=[p for p,t in grounded if semantic(p)!=semantic(goal)and p["reason"]!="project extrapolation"
                          and judge(p,t)in ("pass","fail")and p["weight"]>=60][:6]
    return packet

def pool(packet,text,budget):
    files=packet["source"]
    first=propose(files,packet)[:16]+options(packet,text)[:16]+schemas(files,packet["baseline"]["lines"])[:12]
    a,x=catalogue(packet)
    if a:
        z=[]
        indexes=[]
        for path in dict.fromkeys(e["edit"][0]for e in a):
            ids=[j for j,e in enumerate(a)if e["edit"][0]==path]
            z.append(features(files[path],None,[a[j]for j in ids],x[ids]))
            indexes.extend(ids)
        data=a,np.vstack(z)[np.argsort(indexes)]
        file=P/"restart/constrained-5.npz"
        require(sha(file)==read(file.parent/"pred.json")["constrained"][-1]["sha"],"checkpoint")
        first.extend(a[i]for i in rank(data,Constrained.restore(file),budget))
    return list({key(e["edit"]):e for e in first}.values())[:budget]

def neighborhood(p):
    seen={(p["setup"],p["expr"])}
    for field in ("expr","setup"):
        if not p[field]:continue
        try:
            tree=ast.parse(p[field])
            for n in ast.walk(tree):
                if not isinstance(n,ast.Constant):continue
                v=n.value
                if type(v)==int:vs=[v-1,v+1,0,1,-1]
                elif type(v)==str and 0<len(v)<100:vs=[v.lower(),v.upper(),v.strip(),v+" ",v[:-1],v[1:],v*2]
                elif type(v)==bool:vs=[not v]
                else:continue
                for a in vs:
                    n.value=a
                    q=dict(p,**{field:ast.unparse(tree)})
                    n.value=v
                    tag=q["setup"],q["expr"]
                    if tag in seen:continue
                    seen.add(tag)
                    yield q
        except Exception:continue

def select(packet,edits):
    files=packet["source"]
    goal=packet["goal"]
    controls=packet["controls"]
    suite=[goal]+[c["test"]for c in controls]
    survivors=[]
    charged=0
    for at in range(0,len(edits),12):
        batch=edits[at:at+12]
        charged+=len(batch)
        success=[e for e,o in zip(batch,outcomes(files,[goal],batch))if o and judge(goal,o[0])=="pass"and
                 normalize(o[0])and normalize(o[0])!=normalize(packet["baseline"])]
        for e,out in zip(success,outcomes(files,suite,success)):
            if not out or len(out)!=len(suite)or judge(goal,out[0])!="pass":continue
            if all(normalize(v)==c["observed"]for v,c in zip(out[1:],controls)):survivors.append(e)
        if len(survivors)>=6:break
    def answer(e=None):
        return dict(edit=e["edit"]if e else None,op=e["op"]if e else None,charged=charged)
    arms=dict(first=answer(next(iter(survivors),None)),random=answer(),active=answer())
    traces=dict(survivors=len(survivors),claims=len(packet["claims"]),neighbors=0)
    if not survivors:return dict(arms=arms,trace=traces)
    # First require every additional explicit obligation. Parent values alone are never a goal.
    required=packet["claims"]
    if required:
        survivors=[e for e,o in zip(survivors,outcomes(files,required,survivors))if o and len(o)==len(required)
                   and all(judge(p,r)=="pass"for p,r in zip(required,o))]
    traces["supported"]=len(survivors)
    if not survivors:return dict(arms=arms,trace=traces)
    variants=list(itertools.islice(neighborhood(goal),24))
    raw=observe(files,variants)
    evidence=[(q,v)for q,v in zip(variants,raw)if normalize(v)]
    traces["neighbors"]=len(evidence)
    for name in ("active","random"):
        order=list(evidence)
        if name=="random":random.Random(561).shuffle(order)
        else:
            def relevance(pair):
                q,v=pair
                hits=set(map(tuple,v["lines"]))
                touched=sum((e["edit"][0],files[e["edit"][0]].count("\n",0,e["edit"][1])+1)in hits for e in survivors)
                return (touched*(len(survivors)-touched),touched,int(v["phase"]=="value"))
            order.sort(key=relevance,reverse=True)
        checks=order[:6]
        if not checks:
            arms[name]=answer(survivors[0])
            continue
        tests,old=zip(*checks)
        scores=[]
        for j,out in enumerate(outcomes(files,list(tests),survivors)):
            if not out or len(out)!=len(old):continue
            # Penalize newly created crashes. Changes to values are ambiguous.
            # Existing crashes can be legitimate. Never reward arbitrary suppression.
            cost=sum(1 for a,b in zip(old,out)if a["phase"]=="value"and (not normalize(b)or b["phase"]!="value"))
            scores.append((cost,j))
        traces[name]=scores
        if scores and min(scores)[0]==0:arms[name]=answer(survivors[min(scores)[1]])
    return dict(arms=arms,trace=traces)

def experiment(files,text,budget=96):
    p=intake(files,text)
    return p,solve(files,text,p,budget)

def solve(files,text,p,budget=96):
    if "test"not in p:return dict(arms={},trace={})
    packet=dict(p,source=files)
    return select(packet,pool(packet,text,budget))
