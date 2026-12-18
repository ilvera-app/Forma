"""Additional out-of-sample differential tests. No changes to the learner or its raw patch."""
from .growth_cases import get,P,D
from discovery.field_think import normalize
from discovery.field_grade import batch
from discovery.joint_guest import restricted
from discovery.field_lab import bundle
from intent_core.guest import PROGRAM
from forma.paths import *
import ast,itertools,random,math,difflib,subprocess
from concurrent.futures import ProcessPoolExecutor
class Fold(ast.NodeTransformer):
    def visit_IfExp(self,node):
        self.generic_visit(node)
        b=node.orelse
        if isinstance(b,ast.IfExp)and ast.dump(node.body)==ast.dump(b.body):
            return ast.IfExp(ast.BoolOp(ast.Or(),[node.test,b.test]),node.body,b.orelse)
        return node
def files():
    lock=read(D/"followup.json")
    stats=lock["result"]
    orig=read(P/"proposals/90.json")["results"]["updated"]["edit"]
    path,l,h,v=orig
    job=get(read(D/"harvest.json")["jobs"][90])
    src=job["source"][path]
    part=src[:l]+v+src[h:]
    actual=part[:stats["start"]]+stats["expression"]+part[stats["end"]:]
    require(key(actual)==lock["source"],"changed hypothesis")
    s=ast.unparse(Fold().visit(ast.parse(stats["expression"],mode="eval")))
    simple=part[:stats["start"]]+s+part[stats["end"]:]
    return job,path,[actual,simple]
def test(args):
    variant,queries=args
    job,path,members=files()
    data=job["source"]|{path:members[variant]}
    checks=[dict(setup="import more_itertools as mi",expr=f"mi.nth_combination_with_replacement({p!r}, {r}, {j})")for p,r,j in queries]
    outcomes=batch(data,checks)
    result=[]
    for (pool,r,index),r0 in zip(queries,outcomes,strict=True):
        try:
            expected=list(itertools.combinations_with_replacement(pool,r))[index]
            ok=bool(normalize(r0)and r0["kind"]=="tuple"and ast.literal_eval(r0["representation"])==expected)
        except (ValueError,IndexError)as e:
            ok=normalize(r0)==["error",type(e).__name__]
        result.append(bool(ok))
    return result
def main():
    job,path,members=files()
    stats=read(D/"followup.json")["result"]
    existing=read(D/"boundaries.json")["cases"]
    seen={key(x)for x in existing+stats["inputs"]}
    more=[]
    rng=random.Random(3017)
    for pool in ["","p","xx","xyz","Ωβγδ","abraca",[],[1],[1,1],[7,2,7],list(range(5)),list(range(7))]:
        for r in range(-2,11):
            n=len(pool)
            count=math.comb(n+r-1,r)if n>0 and r>=0 else int(not r)
            for i in sorted({-count-1,-count,-1,0,1,count//2,count-1,count,rng.randint(-count-2,count+2)}):
                q=[pool,r,i]
                if key(q)not in seen:
                    seen.add(key(q))
                    more.append(q)
    ids=existing+more
    jobs=[(v,ids[j:j+100])for v in [0,1]for j in range(0,len(ids),100)]
    with ProcessPoolExecutor(4)as workers:out=sum(workers.map(test,jobs),[])
    summary={}
    for i,tag in enumerate(["learned","folded"]):
        answers=out[i*len(ids):(i+1)*len(ids)]
        summary[tag]=dict(original=sum(answers[:len(existing)]),new=sum(answers[len(existing):]),failures=[q for q,ok in zip(ids,answers)if not ok])
    print(len(existing),len(more),{a:(v["original"],v["new"])for a,v in summary.items()})
    seal(D/"challenge.json",dict(summary=summary,original=len(existing),new=len(more),cases=more,program=sha(__file__)))
    if all(out):
        src=job["source"][path]
        diff="".join(difflib.unified_diff(src.splitlines(True),members[1].splitlines(True),fromfile="a/"+path,tofile="b/"+path))
        atomic(D/"simplified.patch",diff.encode())
if __name__=="__main__":main()
