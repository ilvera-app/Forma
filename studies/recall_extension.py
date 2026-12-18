"""Adversarial follow-up after observing a gratuitous absolute value in one result."""
from __future__ import annotations

from collections import Counter
import itertools
from pathlib import Path
import z3

from forma import lab
from forma.proof import python_expression,symbolic,direct
from forma.concepts import INT
from forma.paths import read,key,digest,require,sha,seal,canonical
from .recall import ROOT,CACHE,SIZE


def extension():
    contract=read(ROOT/"commit.json")
    registry=read(ROOT/"roster.json")
    require(sha(CACHE/"truth.json")==registry["concealed"]and sha(ROOT/"roster.json")==contract["original"],
            "Unexpected reference")
    labels=read(CACHE/"truth.json")
    totals=Counter()
    details=[]
    for j in range(SIZE):
        path=CACHE/"examples"/str(j)/"outputs.json"
        pledge=ROOT/f"offers-{j}.json"
        require(sha(pledge)==contract["offers"][str(j)]and sha(path)==read(pledge)["selection"],"Revised proposal")
        offer=read(path)["shared"]["actual"]
        text=offer["program"]
        target=offer["name"]
        ast=python_expression(text,target,("x0","x1"),(INT,INT))
        x,y=z3.Ints("x y")
        result,_=symbolic(ast,(x,y),(-100,100),False,z3)
        a,b,c=labels[j]["map"]
        goal=a*y+b*x+c
        cases=list(map(list,itertools.product((-999,-111,-17,-5,-1,0,1,7,23,211),repeat=2)))
        claims={}
        for name,assertions in [("nonnegative",[x>=0,y>=0]),("signed",[])]:
            check=z3.Solver()
            check.set(timeout=1000)
            check.add(result!=goal,*assertions)
            status=check.check()
            witness=None
            if status==z3.sat:
                example=check.model()
                row=[example.eval(p,model_completion=True).as_long()for p in (x,y)]
                cases.append(row)
                u,v=row
                witness=dict(arguments=row,expected=a*v+b*u+c,observed=direct(ast,row))
                require(witness["expected"]!=witness["observed"],"Wrong counterexample")
            claims[name]=dict(outcome=str(status),counterexample=witness)
            totals[name+"_proofs"]+=int(status==z3.unsat)
            totals[name+"_unknown"]+=int(status==z3.unknown)
        (receipt,),cost=lab.execute([text],target,cases,mode="exact")
        require(len(receipt.results)==len(cases)and all(r["ran"]and r["value"]==direct(ast,row)
                for r,row in zip(receipt.results,cases,strict=True)),"Concrete check failed")
        actual=sum(r["value"]==a*v+b*u+c for (u,v),r in zip(cases[:100],receipt.results[:100]))
        totals.update(functions=1,grid=100,grid_matched=actual)
        details.append(dict(index=j,source=digest(text.encode()),name=target,claims=claims,
                            grid_matched=actual,receipt=receipt.summary()))
        if actual!=100:print(j,text,actual,claims,flush=True)
    summary=dict(analysis="follow-up stress test after source review",scope="pure generated arithmetic over mathematical Python integers",
                 reference=sha(ROOT/"results.json"),script=sha(__file__),evidence=details,counts=totals,
                 solver=z3.get_version_string(),excluded="resource limits, hardware overflow and user intent")
    print(totals,seal(ROOT/"signed.json",summary),flush=True)


if __name__=="__main__":extension()
