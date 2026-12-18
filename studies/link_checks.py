"""Exercise dependency identity independently of project-level acceptance."""
from __future__ import annotations

from itertools import product
import sys
from forma import lab
from forma.linked import link
from forma.paths import HOME,STATE,seal,sha,component_name,require,key
from forma.project import Project

A="package/cost.py"
B="package/discount.py"
C="package/checkout.py"
D="package/rules.py"
ORIGINAL={A:"def cost(units, rate):\n    return units * rate\n",
          B:"from .rules import adjusted\n\ndef discount(raw):\n    return adjusted(raw) + 1\n",
          C:"from package.cost import cost\nfrom package.discount import discount\n\n"
            "def checkout(count, rate):\n    return discount(cost(count, rate))\n",
          D:"def adjusted(price):\n    return max(0, price - 7)\n",
          "package/__init__.py":""}


def exercise(label):
    situations=[]
    for k in (0,1,7,10):
        p=Project.from_text("case",{**ORIGINAL,D:ORIGINAL[D].replace("7",str(k))})
        projection=link(p,C,"checkout")
        require(set(f for f,h in projection.sources)=={A,B,C,D}and
                all(h==p.manifest[f]for f,h in projection.sources),"Incomplete links")
        rows=[list(r)for r in product(range(-6,7),range(-8,9))]
        (v,),stats=lab.execute([projection.source],"checkout",rows,mode="exact")
        require(v.matched([max(0,x*y-k)+1 for x,y in rows]),"Divergent execution")
        situations.append(dict(case=k,n=len(rows),code=projection.identity,files=projection.sources,effect=key(v.results)))
    require(len({x["code"]for x in situations})==4,"Stale code reused")
    variants=[
      ("missing",{B:""}),
      ("double",{A:ORIGINAL[A]+"\n"+ORIGINAL[A]}),
      ("import_alias",{C:ORIGINAL[C].replace("import cost","import cost as cost")}),
      ("name_collision",{"package/cost/__init__.py":ORIGINAL[A]}),
      ("unknown_module",{C:ORIGINAL[C].replace("package.cost","foreign.cost")}),
      ("indirect",{C:"import package.cost\n"+ORIGINAL[C].replace("from package.cost import cost\n","").replace("cost(count","package.cost.cost(count")}),
      ("invalid_rebind",{A:ORIGINAL[A]+"cost=9\n"}),
      ("global_rebind",{D:"max=5\n"+ORIGINAL[D]}),
      ("decorator",{D:"@staticmethod\n"+ORIGINAL[D]}),
      ("same_name",{A:"def adjusted(x):\n    return x\n\n"+ORIGINAL[A].replace("units * rate","adjusted(units * rate)")}),
      ("namespace",{B:ORIGINAL[B].replace("import adjusted","import *")}),
      ("cycle",{D:"from .checkout import checkout\n\ndef adjusted(price):\n    return checkout(price, 1)\n"}),
      ("import_as_builtin",{A:"def max(x):\n    return x\n\n"+ORIGINAL[A].replace("units * rate","max(units * rate)")})]
    result=[]
    for kind,revision in variants:
        p=Project.from_text("case",{**ORIGINAL,**revision})
        try:
            module=link(p,C,"checkout")
            result.append(dict(case=kind,blocked=False,hash=module.identity))
        except ValueError as exc:
            result.append(dict(case=kind,blocked=True,reason=str(exc)))
    print("New source executions",sum(t["n"]for t in situations),"rejected",sum(m["blocked"]for m in result),
          "of",len(result),[t["case"]for t in result if not t["blocked"]])
    print(seal(HOME/"results/sessions"/(component_name(label)+".json"),
         dict(candidates=result,executions=situations,code=sha(__file__),runtime=sha(HOME/"forma/linked.py"))))
    require(all(t["blocked"]for t in result),"An ambiguous binding was accepted")


if __name__=="__main__":exercise(sys.argv[1])
