"""Source-separated acquisition of independent observations. No host execution."""
from __future__ import annotations

import ast,sys,time,json,warnings,random,itertools
from collections import Counter

from forma import lab
from forma.concepts import value,same
from forma.paths import HOME,STATE,seal,sha,key,require,read,digest,canonical
from forma.reason import nearby
from .outcomes import curriculum

HOMEQ=STATE/"questions"
OUT=HOME/"results"/"questions"
PROTOCOL=HOME/"studies/DOUBT.md"
RAW=HOMEQ/"raw"/"cruxeval.txt"
SOURCE="https://github.com/facebookresearch/cruxeval/blob/190faf16d175b5847b0af05d937872b1fb395942/data/cruxeval.jsonl"
EXPECTED="8368b81047dc5014e4caf5a2f97604eff7644e0ecd7415e3ceeb184bbc2e0c96"
WIDTH=4
REPEAT=37


def profile():
    return dict(data=EXPECTED,source=SOURCE,protocol=sha(PROTOCOL),script=sha(__file__),
                guest=sha(HOME/"forma/lab.py"),ideas=sha(HOME/"forma/reason.py"),
                domains=sha(HOME/"forma/concepts.py"),runtime=lab.INTERPRETER_SHA)


def rows(part):
    if part=="challenge":
        require(sha(RAW)==EXPECTED,"Different raw programs")
        for raw in RAW.read_text("utf8").splitlines():
            item=json.loads(raw)
            yield item["code"],"f",item["input"],item["output"],key(item["id"])
    else:
        for t in curriculum(part):
            args,y=t["rows"][0]
            yield t["code"],t["function"],",".join(map(repr,args)),repr(y),key(t["identity"])


def readable(source,target,raw,answer):
    # Only literal values in the call. No constructors, imports or dynamic dispatch on the host.
    stmt=ast.parse("f("+raw+")",mode="eval").body
    require(isinstance(stmt,ast.Call)and not stmt.keywords and len(stmt.args)in (1,2,3),"signature")
    inputs=[value(ast.literal_eval(s))for s in stmt.args]
    result=value(ast.literal_eval(answer))
    tree=lab.limits(source,target)
    f=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==target)
    require(f.name==target and not (f.args.vararg or f.args.kwarg or f.args.defaults or f.args.kwonlyargs or f.args.posonlyargs)
            and len(f.args.args)==len(inputs),"signature")
    require(not any(isinstance(v,(ast.Import,ast.ImportFrom))for v in ast.walk(f)),"local import")
    # Same executable form with different local names counts once.
    class Shape(ast.NodeTransformer):
        def __init__(self):self.words={a.arg:"x"+str(i)for i,a in enumerate(f.args.args)}
        def visit_Name(self,n):
            if isinstance(n.ctx,ast.Store):self.words.setdefault(n.id,"l"+str(len(self.words)))
            n.id=self.words.get(n.id,n.id)
            return n
    identity=key([len(inputs),[ast.dump(y,include_attributes=False)for y in Shape().visit(f).body
                  if not(isinstance(y,ast.Expr)and isinstance(y.value,ast.Constant)and isinstance(y.value.value,str))]])
    return inputs,result,identity


def create(part):
    seen=set()
    for before in ("fit","development"):
        if before==part:break
        seen.update(r["body"]for r in read(OUT/f"list-{before}.json")["items"]if r.get("body"))
    entries=[]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for i,(code,target,raw,answer,uid)in enumerate(rows(part)):
            record=dict(uid=uid,pos=i,code=digest(code.encode()),rejected=None)
            try:
                args,expected,body=readable(code,target,raw,answer)
                record["body"]=body
                require(body not in seen,"previous body")
                seen.add(body)
            except (ValueError,SyntaxError,KeyError,StopIteration,TypeError,IndexError,RecursionError,OverflowError)as exc:
                record["rejected"]=str(exc)if str(exc)in ("previous body","signature","local import")else "outside language or value bounds"
            entries.append(record)
    print(part,len(entries),Counter(t["rejected"]for t in entries),seal(OUT/f"list-{part}.json",dict(pin=profile(),items=entries)),flush=True)


def vary(x,rng):
    if type(x)is int:
        return rng.choice([rng.randint(-15,33),rng.randint(0,55),x+rng.randint(-9,9)])
    if type(x)is float:return float(rng.randint(-20,30))/rng.choice((1,2,5))
    if type(x)is bool:return not x
    if type(x)is str:
        pool="xyZAa T2.9_-:" if not x else x[:64]+" abX917.:_-"
        add="".join(rng.choices(pool,k=rng.randint(1,6)))
        ix=rng.randrange(len(x)+1)
        if rng.randrange(3)==0:return add
        return x[:ix]+add+x[min(len(x),ix+rng.randint(0,len(x)-ix)):]
    if type(x)is list:
        if not x:return [rng.randint(-5,9)for _ in range(rng.randint(1,8))]
        head=next((v for v in x if type(v)is not bool),x[0])
        if rng.randrange(3)==0:
            return [vary(rng.choice(x),rng)for _ in range(rng.randint(0,9))]
        ix=rng.randrange(len(x))
        add=rng.choice([rng.choice(x),vary(head,rng)])
        return x[:ix]+[add]+x[ix+rng.randint(0,1):]
    raise ValueError("outside input")


def generate(x):
    rng=random.Random("responses-3-"+key(x))
    table={}
    def remember(row):
        try:
            k=canonical([value(v)for v in row])
            if len(k)<800:table.setdefault(k,row)
        except ValueError:pass
    remember(x)
    for i,t in enumerate(x):
        for v in nearby(t):
            remember([*x[:i],v,*x[i+1:]])
        for k,y in enumerate(x):
            if k!=i and type(t)is type(y):remember([*x[:i],y,*x[i+1:]])
    for _ in range(500):
        if len(table)>=90:break
        j=rng.randrange(len(x))
        v=[vary(w,rng)if i==j or rng.random()<.30 else w for i,w in enumerate(x)]
        remember(v)
    return list(table.values())[:90]


def unwrap(pair):
    tag,result=pair
    if tag=="list":return value([unwrap(t)for t in result])
    require(type(result).__name__==tag,"not a plain value")
    return value(result)


def actual(code,name,calls):
    typed=[[lab.literal(x)for x in row]for row in calls]
    (out,),cost=lab.execute([code],name,typed,mode="exact",exact_types=True)
    require(out.source==digest(code.encode())and key(typed)==key(out.calls),"Mismatched call identity")
    results={}
    for row,r in zip(calls,out.results):
        if not r["ran"]:continue
        try:v=unwrap(r["value"])
        except (ValueError,TypeError,IndexError,RecursionError):continue
        results[key(row)]=v
    return results,dict(input=key(calls),output=key(results),measured=out.origin,cost=cost)


def observe(code,name,raw,claimed):
    args,example,_=readable(code,name,raw,claimed)
    available=generate(args)
    require(len(available)>=REPEAT and key(available[0])==key(args),"too few distinct inputs")
    values,first=actual(code,name,available)
    base=key(args)
    require(base in values and same(values[base],example),"original not reproduced")
    ranked=sorted([row for row in available[1:]if type(values.get(key(row)))is type(example)],
                 key=lambda row:key(["blind-split-741",row]))
    require(len(ranked)>=REPEAT-1,"too few measured calls")
    selected=[args,*ranked[:REPEAT-1]]
    require(len({key(values[key(row)])for row in selected})>=2,"constant over these calls")
    more,repeat=actual(code,name,selected[::-1])
    require(all(key(row)in more and same(more[key(row)],values[key(row)])for row in selected),
            "repetition failed")
    pairs=[[x,values[key(x)]]for x in selected]
    require(len(pairs)==len({key(x)for x,y in pairs})==REPEAT,"Non-distinct selection")
    return pairs,[first,repeat]


def acquire(part,worker):
    manifest=read(OUT/f"list-{part}.json")
    require(manifest["pin"]==profile(),"Measurement procedure changed")
    pin=key(manifest)
    start=time.monotonic()
    files={}
    records=[]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for r,(code,name,raw,claim,uid)in zip(manifest["items"],rows(part),strict=True):
            i=r["pos"]
            if r["rejected"]or i%WIDTH!=worker:continue
            require(r["code"]==digest(code.encode())and uid==r["uid"],"Mismatched source")
            dst=HOMEQ/"measured"/part/f"{i}.json"
            if not dst.exists():
                try:
                    pairs,experiments=observe(code,name,raw,claim)
                    data=dict(pairs=pairs,experiments=experiments,reason=None)
                except (ValueError,IndexError,RecursionError,OverflowError,TypeError)as exc:
                    reason=str(exc)
                    if reason not in ("original not reproduced","too few measured calls","too few distinct inputs",
                                       "constant over these calls","repetition failed"):raise
                    data=dict(reason=reason)
                seal(dst,dict(**data,pin=pin,owner=uid))
            v=read(dst)
            require(v["pin"]==pin and v["owner"]==uid,"Evidence binding lost")
            files[str(i)]=sha(dst)
            records.append(v["reason"])
            if len(records)%20==0:print(part,worker,len(records),round(time.monotonic()-start,1),flush=True)
    print(part,worker,Counter(records),seal(OUT/f"meters-{part}-{worker}.json",dict(pin=pin,records=files)),flush=True)


def divide(part):
    group=read(OUT/f"list-{part}.json")
    require(group["pin"]==profile(),"Different program family")
    pin=key(group)
    files={}
    causes=Counter()
    for worker in range(WIDTH):
        r=read(OUT/f"meters-{part}-{worker}.json")
        require(r["pin"]==pin,"Changed source")
        files.update(r["records"])
    seen=set()
    for before in ("fit","development"):
        if before==part:break
        seen.update(r["identity"]for r in read(OUT/f"sample-{before}.json")["items"])
    records=[]
    for row in group["items"]:
        if row["rejected"]:
            causes[row["rejected"]]+=1
            continue
        i=row["pos"]
        f=HOMEQ/"measured"/part/f"{i}.json"
        require(sha(f)==files[str(i)],"Corrupt call ledger")
        v=read(f)
        if v["reason"]:
            causes[v["reason"]]+=1
            continue
        pairs=v["pairs"]
        identity=key(sorted(map(key,pairs)))
        if identity in seen:
            causes["repeated measurement history"]+=1
            continue
        seen.add(identity)
        context=dict(examples=pairs[:3],queries=[x for x,y in pairs[3:13]])
        dest=HOMEQ/part
        token=key(context)
        records.append(dict(identity=identity,index=i,question=seal(dest/"inputs"/(token+".json"),context),
                     available=seal(dest/"instrument"/(token+".json"),dict(origin=sha(f),values=[y for x,y in pairs[3:13]])),
                     withheld=seal(dest/"sealed"/(token+".json"),pairs[13:]),source=sha(f)))
    require(len(set(t["question"]for t in records))==len(records),"Duplicate public data")
    require(sum(causes.values())+len(records)==len(group["items"]),"Lost subject")
    print(part,len(records),causes,seal(OUT/f"sample-{part}.json",dict(pin=pin,items=records,excluded=causes)),flush=True)


if __name__=="__main__":
    if sys.argv[1]=="index":
        for part in ("fit","development","challenge"):create(part)
    elif sys.argv[1]=="acquire":
        for part in sys.argv[3:]:acquire(part,int(sys.argv[2]))
    else:
        for part in sys.argv[2:]:divide(part)
