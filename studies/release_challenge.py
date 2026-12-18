"""Try to falsify every passing in-tree patch. Post-hoc inputs, no model feedback."""
from studies.horizon_packages import *


def challenge():
    selected=read(RESULT/"packages.json")["ledger"]
    cases=contracts()
    passing=[i for i,x in enumerate(selected)if x["assessment"]=="pass"]
    require(passing==[8,73,77],"Different release results")
    results=[]
    for i,probe in [(8,""),(73,"plain"),(77,"\x1b[0m")]:
        t=cases[i]
        n=t["name"]
        inputs=[[probe]]
        require(inputs[0]not in [x for x,y in t["rows"]],"Seen before")
        f=STORE/"packages"/f"{i:04}.json"
        require(sha(f)==read(RESULT/"packages-lock.json")[i],"Changed proposal")
        doc=read(f)
        code=apply_patch(doc["base"],doc["dest"],doc["patch"])
        def find(tree):
            return next(f for f in tree.body if isinstance(f,ast.FunctionDef)and f.name==n)
        proposed=ast.unparse(find(ast.parse(code)))
        archive=dict(files("projects",t["package"]))
        fn=find(ast.parse(archive[t["file"]]))
        if i==77:
            content=next(b for p,b in archive.items()if p.endswith("/test_compat.py")).decode()
            require("test_strip_ansi_is_superset_of_legacy"in content and 'assert strip_ansi(seq) == ""'in content
                and '"0", "1;2"'in content and '["m", "H"'in content,"Click example missing")
            require('_ansi_re.sub' in ast.unparse(fn),"Changed release")
            origin="Click test_strip_ansi_is_superset_of_legacy, params 0, final m"
            expected=""
        else:
            fn.returns=None
            for a in fn.args.args:a.annotation=None
            (response,),_=lab.execute([ast.unparse(fn)],n,inputs,mode="exact")
            require(response.results[0]["ran"],"Cannot evaluate reference")
            expected=response.results[0]["value"]
            origin="Isolated execution of original source with type annotations removed"
        (reply,),_=lab.execute([proposed],n,inputs,mode="exact")
        results.append(dict(package=t["package"],name=n,input=probe,expected=expected,observed=reply.results[0],
                   passes=reply.matched([expected]),evidence=origin,reference=key(archive[t["file"]].hex()),proposal=sha(f)))
    seal(RESULT/"supplement-releases.json",dict(source=sha(__file__),posthoc=True,results=results))
    print([(r["package"],r["passes"])for r in results])


if __name__=="__main__":challenge()
