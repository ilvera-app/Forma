"""Independent, post-diagnosis sweep on the algorithmic example. No credit in V2."""
from .grounded_grade import *
import math,difflib,subprocess,tempfile
from pathlib import Path
def run():
    i=50
    diagnostics=read(ROOT/"paired-dev.json")
    edit=next(r["choice"]["edit"]for r in diagnostics["rows"]if r["i"]==i)
    lock=read(ROOT/"v2-lock.json")
    require(design()==lock["protocol"]and sha(OUT/"replay/issue-50.json")==lock["panels"]["replay"][i],"predictions")
    meta=read(P/"owner.json")[i]
    parent=project(meta)
    fixed=snapshot(meta["repo"],meta["fixed"])
    path,a,b,txt=edit
    with tempfile.TemporaryDirectory()as d:
        target=Path(d)/path
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(parent[path].encode())
        subprocess.run(["git","-c","core.autocrlf=false","apply",str(ROOT/"review-50.patch")],cwd=d,check=True)
        require(target.read_bytes()==(parent[path][:a]+txt+parent[path][b:]).encode(),"apply")
    suite=[]
    valid=0
    setup="from more_itertools import combination_with_replacement_index as rank\nfrom itertools import combinations_with_replacement as generate"
    invalid=[]
    for n in range(6):
        for slot in range(-1,n):
            pool=list(range(11,11+n))
            if slot>=0:pool[slot]=None
            for width in range(5):
                if n==0 and width>0:continue
                valid+=math.comb(n+width-1,width)if n else int(not width)
                suite.append(dict(setup=setup,expr=f"sum(rank(item,{pool!r}) != i for i,item in enumerate(generate({pool!r},{width})))",op="equal",want="0"))
            absent=None if slot<0 else -99
            for item in [(absent,),tuple(pool)+(absent,)]+([(pool[-1],pool[0])]if n>=2 else []):
                invalid.append(dict(setup=setup,expr=f"rank({item!r},{pool!r})",op="raises",want="ValueError"))
    def check(files,e):
        def results(xs):
            out=[]
            for j in range(0,len(xs),28):out.extend(batch(files,xs[j:j+28],e))
            return out
        vs=results(suite)
        bad=results(invalid)
        return dict(valid_groups=sum(judge(q,r)=="pass"for q,r in zip(suite,vs,strict=True)),
                    invalid=sum(judge(q,r)=="pass"for q,r in zip(invalid,bad,strict=True)))
    with context():
        info=dict(uid=meta["uid"],base=meta["base"],valid_examples=valid,groups=len(suite),invalid=len(invalid),
            before=check(parent,None),proposed=check(parent,edit),developer=check(fixed,None),diagnostic=key(diagnostics),grader=sha(__file__))
    print(info)
    seal(ROOT/"paired-nonempty.json",info)
if __name__=="__main__":run()
