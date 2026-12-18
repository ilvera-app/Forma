"""Post-hoc sensitivity studies. Do not mix these with the frozen primary results."""
from intent_core.trial import *
from concurrent.futures import ProcessPoolExecutor
from intent_core.agent import solve,observe
from intent_core.readout import FENCE,INLINE,PROMPT,clean
from intent_core.ports import CODE
from intent_core.guest import validate
from intent_core.project import roots,modules
import copy,itertools

TAG="holdout"
SUP=STORE/"extension"
RES=OUT/"extension"


def strip_report(s):
    s=clean(s)
    def replace(m):
        kind=m[2].strip().lower()
        body=m[3]
        remove=bool(kind in ("py","python","python3","ipython","pycon")or CODE.search(body)or
              re.search(r"(?m)^\s*(?:\w+\.)*\w+\s*\(",body))
        return "\n" if remove else m[0]
    s=FENCE.sub(replace,s)
    s=INLINE.sub(lambda m:" "if "(" in m[1]or "="in m[1] or "import "in m[1]else m[0],s)
    s="\n".join(line for line in s.splitlines()if not PROMPT.match(line)and not CODE.search(line)and
             not re.search(r"(?m)^\s*(?:\w+\.)*\w+\s*\(|(?:\w+\.)+\w+\s*\(",line))
    return s.strip()


def changes(brief,p):
    """Replace one data atom everywhere. For equality mirror it through the expected value."""
    if p["op"]not in ("equal","completes","raises","predicate","same"):return
    s0=ast.parse(p["setup"])
    x0=ast.parse(p["expr"],mode="eval")
    pool=[]
    for parent in (x0,s0):
        for node in ast.walk(parent):
            if isinstance(node,ast.Constant) and type(node.value)in (str,int):
                pool.append(node.value)
    used=set()
    for val in pool:
        if type(val)is str:
            for m in re.finditer(r"\b(?:[A-Za-z][\w]{0,40}|[0-9]{1,6})\b",val):
                token=m[0]
                if token.isdigit():replacement=str(int(token)+17)
                else:replacement="probe"+key([val,token])[:5]
                pattern=r"\b"+re.escape(token)+r"\b"
                rule=lambda v:re.sub(pattern,replacement,v)if isinstance(v,str)else v
                if replacement in brief:continue
                yield from make_variant(p,rule,replacement,used,brief)
        elif -1000<val<1000:
            new=val+17
            if re.search(r"\b"+str(new)+r"\b",brief):continue
            rule=lambda v:new if type(v)is int and v==val else v
            yield from make_variant(p,rule,new,used,brief)


def make_variant(p,rule,changed,used,brief):
    class Edit(ast.NodeTransformer):
        def visit_Constant(self,node):
            return ast.copy_location(ast.Constant(rule(node.value)),node)
    def alter(s,mode):
        return ast.unparse(Edit().visit(ast.parse(s,mode=mode)))
    q=dict(p,setup=alter(p["setup"],"exec"),expr=alter(p["expr"],"eval"))
    if p["op"]=="equal":
        new=alter(p["want"],"eval")
        if new==p["want"]:return
        q.update(want=new)
    if (q["setup"],q["expr"])==(p["setup"],p["expr"])or key(q)in used:return
    used.add(key(q))
    yield q,changed


def generate(job):
    rows,pin=corpus(TAG)
    ids=job
    warnings.simplefilter("ignore")
    for i in ids:
        r=rows[i]
        f=SUP/"pred"/f"{i:04}.json"
        if f.exists():continue
        original=read(STORE/TAG/"pred"/f.name)["result"]
        files=tree(r,STORE/"public",pin["stores"][r["repo"]][0])
        txt=strip_report(r["brief"])
        out=dict(uid=r["uid"],modified=clean(r["brief"])!=txt,has_probe=False,generated=0)
        if out["modified"]:
            try:resp=solve(txt,files)
            except Exception:resp={}
        else:resp=original
        choice=resp.get("selected",{}).get("combined")
        if choice is not None:
            out["redacted"]=decode(base64.b64decode(resp["graph"]))[choice]
        ix=original.get("selected",{}).get("combined")
        if ix is not None:
            plan=decode(base64.b64decode(original["graph"]))[ix]
            out["has_probe"]=True
            seen=next(v["base"]for v in original["actual"]if v["index"]==ix)
            options=list(itertools.islice(changes(r["brief"],plan),12))
            out["generated"]=len(options)
            if options:
                try:
                    observations,status=observe(files,[x[0]for x in options])
                    fits=[]
                    for (probe,token),observed in zip(options,observations):
                        if judge(probe,observed)!="fail"or seen.get("error")!=observed.get("error"):continue
                        if observed.get("error")and not seen.get("error"):continue
                        a={tuple(k)for k in seen["hit"]};b={tuple(k)for k in observed["hit"]}
                        if not a&b:continue
                        fits.append((len(a^b),key(probe),probe,token))
                    if fits:
                        delta,_,q,token=min(fits)
                        out.update(variant=q,token=token,delta=delta)
                except (ValueError,TypeError,SyntaxError,RecursionError):out.update(skip=True)
        seal(f,out)


def check(job):
    rows,pin=corpus(TAG)
    lock=read(RES/"answers.json")["stamps"]
    for i in job:
        f=SUP/"pred"/f"{i:04}.json"
        path=SUP/"scores"/f.name
        if path.exists():continue
        require(lock[str(i)]==sha(f),"Changed response")
        r=rows[i]
        d=read(f)
        out={}
        if "redacted"in d or "variant"in d:
            old,new=[tree(r,STORE/m,pin["stores"][r["repo"]][k])for k,m in enumerate(("public","judge"))]
            changed={p for p in set(old)|set(new) if old.get(p)!=new.get(p)}
            for tag in ("redacted","variant"):
                if tag not in d:continue
                claim=d[tag]
                result=[]
                for files in (old,new):
                    for rep in range(2):
                        v,stat=observe(files,[claim])
                        response=v[0]or {}
                        result.append(dict(state=judge(claim,response),touch=bool(changed&{p for p,n in response.get("hit",[])}),
                             digest=deterministic(response),value=response.get("representation",response.get("error"))))
                good=([v["state"]for v in result]==["fail","fail","pass","pass"]and
                    all(v["touch"]for v in result)and result[0]["digest"]==result[1]["digest"]and
                    result[2]["digest"]==result[3]["digest"]and claim["op"]!="exclude")
                out[tag]=dict(ok=good,replay=result)
        seal(path,out)


def main():
    rows,pin=corpus(TAG)
    require(sha(OUT/TAG/"scores.json")==read(OUT/TAG/"audit.json")["scores"],"Changed primary")
    seal(RES/"protocol.json",dict(posthoc=True,n=len(rows),start="After primary scores",source=sha(__file__),primary=sha(OUT/TAG/"scores.json")))
    perm=list(range(len(rows)))
    random.Random(68151).shuffle(perm)
    with ProcessPoolExecutor(max_workers=WORKERS)as pool:
        list(pool.map(generate,[perm[i::WORKERS]for i in range(WORKERS)]))
        stamps={str(i):sha(SUP/"pred"/f"{i:04}.json")for i in perm}
        seal(RES/"answers.json",dict(stamps=stamps,plan=sha(RES/"protocol.json")))
        print("locked",len(stamps),flush=True)
        list(pool.map(check,[perm[i::WORKERS]for i in range(WORKERS)]))
    stats=Counter()
    successes=[]
    for i,r in enumerate(rows):
        value=read(SUP/"pred"/f"{i:04}.json")
        scored=read(SUP/"scores"/f"{i:04}.json")
        stats["reduced"]+=int(value["modified"])
        stats["generated"]+=value["generated"]
        for tag,v in scored.items():
            stats[tag]+=1
            if v["ok"]:
                stats[tag+"_ok"]+=1
                successes.append(dict(uid=r["uid"],i=i,tag=tag,plan=value[tag],replay=v["replay"]))
    seal(RES/"results.json",dict(totals=stats,successes=successes,lock=sha(RES/"answers.json")))
    print(stats)


if __name__=="__main__":main()
