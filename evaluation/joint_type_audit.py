"""Post-hoc stricter replay. All predictions locked before these extra checks."""
from evaluation.joint_human import *
from discovery.joint_guest import PROGRAM,suite
from concurrent.futures import ProcessPoolExecutor

class Strict(ast.NodeTransformer):
    def visit_Compare(self,n):
        n=self.generic_visit(n)
        if len(n.ops)==1 and isinstance(n.ops[0],ast.Eq):
            return ast.Call(ast.Name("_equal",ast.Load()),[n.left,n.comparators[0]],[])
        return n

def audit(sources,entry,visible,hidden):
    def rewrite(text):
        return ast.unparse(ast.fix_missing_locations(Strict().visit(ast.parse(suite(text,entry)))))
    check='''
def _equal(a,b):
    if isinstance(a,bool) or isinstance(b,bool):
        return type(a)==type(b) and a==b
    if isinstance(a,(list,tuple)) and isinstance(b,(list,tuple)):
        return type(a)==type(b) and len(a)==len(b) and all(_equal(x,y) for x,y in zip(a,b))
    return a==b
'''
    script=PROGRAM.split('print("WITNESS"')[0].replace('exec(SUITE,g)','exec(tests,g)').replace('def evaluate(code):','def evaluate(code,tests):')
    prefix="NAME="+repr(entry)+"\nPROGRAMS="+repr(sources)+"\nTESTS="+repr([check+rewrite(visible),check+rewrite(hidden)])+"\n"
    out=restricted(prefix+script+'\nprint("AUDITED"+json.dumps([[evaluate(c,t) for t in TESTS]for c in PROGRAMS]))')
    if not out:return None
    return json.loads(out.split(b"AUDITED")[-1])

def worker(item):
    t,r=item
    rec=read(F/"proposals"/f"{t}.json")
    v=read(F/"public.json")[r["i"]]
    hidden=read(F/"private.json")[r["i"]]
    src,actions=catalogue(v)
    sources=[src]
    index={}
    for arm in arms:
        if not r[arm]["strict"]:continue
        code=patch(src,[actions[j]for j in rec["answers"][arm]["chosen"]])
        if code not in sources:sources.append(code)
        index[arm]=sources.index(code)
    if not index:return {}
    results=audit(sources,v["entry_point"],v["example_test"],hidden)
    if not results:return {a:"unavailable"for a in index}
    verdict={}
    for a,j in index.items():
        first=results[0][1]
        shown=set(call for case in [results[0][0],results[j][0]]for group in case[1]for call in group)
        distinct=any(not ok and calls and set(calls).isdisjoint(shown) for ok,calls in zip(first[0],first[1]))
        verdict[a]="mismatch"if not all(map(passed,results[j]))else "duplicate"if not distinct else "pass"
    return verdict
if __name__=="__main__":
    pin()
    rows=read(R/"scores.json")["rows"]
    with ProcessPoolExecutor(4)as pool:checks=list(pool.map(worker,enumerate(rows)))
    summary={a:{k:sum(r.get(a)==k for r in checks)for k in ["pass","mismatch","unavailable","duplicate"]}for a in arms}
    print(summary)
    seal(R/"audit.json",dict(summary=summary,checks=checks,original=sha(R/"scores.json"),audit=sha(__file__)))
