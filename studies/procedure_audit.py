"""Verify receipts and execute synthesized code again using a structurally independent evaluator."""
import sys,zlib,json
from collections import Counter
import numpy as np
from forma.paths import *
from . import procedure_owner as a,dimension_owner as b,challenge_owner as c
from . import relation_data as env,projected_owner,ordered_owner
from . import intuition_audit


def evaluate(t,x):
    if t=="x":return x
    if t=="i":return np.broadcast_to(np.eye(x.shape[-1],dtype=bool),x.shape)
    op=t[0]
    if op=="loop":
        v=x
        for _ in range(x.shape[-1]**2+2):
            new=evaluate(t[1],v)
            if new is None:return None
            if np.array_equal(new,v):return v
            v=new
        return None
    if op=="table":
        u=evaluate(t[3],x)
        v=evaluate(t[4],x)
        if u is None or v is None:return None
        index=u.astype(int)+2*v
        if not np.all((t[2]>>index)&1):return None
        return ((t[1]>>index)&1).astype(bool)
    u=evaluate(t[1],x)
    if u is None:return None
    if op=="not":return ~u
    if op=="t":return u.transpose(0,2,1)
    if op=="call":return evaluate(t[2],u)
    v=evaluate(t[2],x)
    if v is None:return None
    if op=="and":return u&v
    if op=="or":return u|v
    if op=="xor":return u^v
    if op=="mul":return u@v
    raise ValueError(op)


def unpack(n,xs):
    return np.array([[(x>>i)&1 for i in range(n*n)]for x in xs],dtype=bool).reshape((-1,n,n))


def run(mod):
    out=mod.OUT
    locked=read(out/"lock.json")
    before=read(out/"before.json")
    require(mod.sources()==locked["sources"]==before["sources"],"Source mismatch")
    scores=read(out/"scores.json")
    require(len(scores)==len(before["tasks"])==len(locked["archives"]),"Incomplete")
    sums={k:Counter()for k in scores[0]["rows"]}
    actual=0
    for i,t in enumerate(before["tasks"]):
        h=locked["archives"][str(i)]
        record=read(out/f"{i:02}.json")
        if mod==c:
            result=c.grade(i,t,h,before["projects"])
            tests=[(n,b.testset(i+901,n)) for n in (8,13,16)]+[(24,[r["input"]for r in before["projects"]])]
        else:
            result=mod.grade(i,t,h)
            tests=[(n,mod.testset(i,n)) for n in ((6,9,15) if mod==a else (8,11,17))]
        require(result==scores[i],"Grade mismatch")
        for arm,values in result["rows"].items():sums[arm].update(values)
        measure=a.measure if mod==a else b.measure
        for n,xs in tests:
            inp=unpack(n,xs)
            goal=unpack(n,[measure(t["spec"],n,x)for x in xs])
            for arm,entry in record["rows"].items():
                prog=entry["program"]
                if not prog:continue
                y=evaluate(prog,inp)
                fast=b.search.execute(prog,n,xs)
                require((y is None)==(fast is None),"Termination mismatch")
                if y is not None:require(np.array_equal(y,unpack(n,fast)),"Different interpreter results")
                if result["rows"][arm]["solved"]:require(np.array_equal(y,goal),"Wrong admitted program")
                actual+=len(xs)
    require(sums==read(out/"summary.json")["all"],"Aggregate mismatch")
    seal(out/"audit.json",dict(script=sha(__file__),program_inputs=actual,tasks=len(scores),
           scores=sha(out/"scores.json"),summary=sha(out/"summary.json"),manifest=sha(out/"lock.json")))
    print(out.name,len(scores),actual)

if __name__=="__main__":
    mode=sys.argv[1]
    if mode=="projected":intuition_audit.compare(projected_owner,"mutual","checked")
    elif mode=="ordered":intuition_audit.compare(ordered_owner,"mutual","checked")
    else:run(dict(first=a,dimensions=b,challenge=c)[mode])
