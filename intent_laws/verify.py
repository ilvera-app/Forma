"""Independent assessment of the sealed Django preview. Never import project code."""
from .induction import *
from . import relations
from studies.horizon_index import open_tree,open_db,zlib
from studies.horizon_issues import table
from studies.horizon_packages import apply_patch
from forma import lab
import itertools,contextlib


def verify():
    doc=read(OUT/"development.json")
    require(doc["engine"]==sha(relations.__file__)and doc["runner"]==sha(HOME/"intent_laws/reproduce.py"),"Changed generator")
    proposal=doc["proposal"]
    require(proposal["patch"]==(OUT/"development.patch").read_text(),"Unsealed change")
    task=next(row for row in read(LOCAL/"requests.json")if row["id"]==doc["id"])
    files=dict(open_tree(task["repo"])[doc["id"]])
    diff=next(t["test_patch"] for t in rows("archive")if t["instance_id"]==doc["id"])
    ref=next(t["patch"] for t in table("archive")if t["instance_id"]==doc["id"])
    path=proposal["path"]
    testpath=re.search(r"^\+\+\+ b/(.+)",diff,re.M)[1]
    with contextlib.closing(open_db(task["repo"]))as con:
        def source(p):
            oid=files[p]
            return zlib.decompress(con.execute("select code from sources where hash=?",(oid,)).fetchone()[0]).decode()
        base=source(path)
        tests=source(testpath)
    def code(src):
        f=next(n for n in ast.parse(src).body if getattr(n,"name","")==proposal["law"]["name"])
        return ast.unparse(f)
    require(key(base)==proposal["source"],"Changed checkout")
    changed=code(apply_patch(base,path,proposal["patch"]))
    require(changed==proposal["code"],"Wrong patch")
    upstream=code(apply_patch(base,path,ref[ref.index("--- a/"):]))
    def groups(src):
        fn=next(t for t in ast.walk(ast.parse(src))if isinstance(t,ast.FunctionDef)and t.name=="test_"+proposal["law"]["name"])
        require(any(isinstance(n,ast.Call)and isinstance(n.func,ast.Attribute)and n.func.attr=="assertEqual"for n in ast.walk(fn)),"Unexpected test")
        return list(ast.literal_eval(next(t.value for t in fn.body if isinstance(t,ast.Assign))))
    old=groups(tests)
    full=groups(apply_patch(tests,testpath,diff[diff.index("--- a/"):]))
    new=[p for p in full if p not in old]
    seed={x for x,y in proposal["inferred"]}
    funcs=[code(base),changed,upstream]
    def outputs(inputs):
        result=[[]for f in funcs]
        for j in range(0,len(inputs),256):
            batches,_=lab.execute(funcs,"to_locale",[[v]for v in inputs[j:j+256]],mode="exact")
            for r,b in zip(result,batches):
                require(all(x["ran"]for x in b.results)and len(b.results)==len(inputs[j:j+256]),"Execution failed")
                r.extend(x["value"]for x in b.results)
        return result
    suites={}
    for k,data in (("existing",old),("added",new),("added_unseen",[p for p in new if p[0]not in seed])):
        xs,ys=zip(*data)
        suites[k]=dict(n=len(data),matches=[sum(p==q for p,q in zip(o,ys))for o in outputs(xs)])
    probes={}
    for tag,seps in (("single",["-","_"]),("extended",["-","_"])):
        xs=[a+s+b+tail for a,s,b,tail in itertools.product(["en","EN","fr","zh","SR","abc","ABC"],seps,
              ["US","us","Uk","Hans","hANS","latn","419"],[""]if tag=="single"else["-x-special","-AA","_suffix","-X-TAG"])]
        xs=[x for x in xs if x not in seed and x not in dict(full)]
        a,b,c=outputs(xs)
        repeat=outputs(b)[1]
        unequal=[dict(input=x,ours=y,developer=z)for x,y,z in zip(xs,b,c)if y!=z]
        probes[tag]=dict(n=len(xs),agreement=len(xs)-len(unequal),fixed=sum(x==y for x,y in zip(b,repeat)),
                         regressions=sum(x==z and y!=z for x,y,z in zip(a,b,c)),counterexamples=unequal[:3])
    report=dict(pin=sha(OUT/"development.json"),grader=sha(__file__),source=sha(BASE/"archive.parquet"),examples=suites,
                differential=probes,order=["base","preview","upstream"])
    seal(OUT/"developer-checks.json",report)
    print(suites,probes)


if __name__=="__main__":verify()
