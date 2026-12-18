"""Independent demonstration replay of proposed code. Never alter the projects on disk."""
from studies.horizon_packages import apply_patch
from studies.horizon_assess import *
from forma import lab
import ast,re


def check():
    ready()
    result=[]
    rng=random.Random(631)
    invoice=[[m,c,r]for m in [0,1,3,7,9,13,57,90]for c in [0,1,4,8,19,33,66,100]for r in [0,1,5,11,45,57,88,305]]
    deliveries=[[[]]]+[[[rng.randrange(-25,40) for _ in range(rng.randrange(1,13))]]for _ in range(511)]
    for q in read(OUT/"examples.json")["records"]:
        if not q.get("patch"):continue
        root=HOME/"examples"/q["example"]
        before={}
        after={}
        for patch in re.split(r"(?m)(?=^--- a/)",q["patch"]):
            if not patch:continue
            name=patch.splitlines()[0][6:]
            base=(root/name).read_text(encoding="utf-8")
            before[name]=base
            after[name]=apply_patch(base,name,patch)
        def combine(source):
            return "\n\n".join(ast.unparse(node)for raw in source.values()for node in ast.parse(raw).body if isinstance(node,ast.FunctionDef))
        if q["example"]=="ferry":
            before["invoice"]=after["invoice"]=(root/"ferry/invoice.py").read_text()
            target="invoice"
            x=invoice
            expected=[min(a,b)*c for a,b,c in x]
        else:
            target="units_received"
            x=deliveries
            expected=[sum(max(v,0)for v in a)for a, in x]
        replies,cost=lab.execute([combine(before),combine(after)],target,x,mode="exact")
        both=[sum(reply.flags(expected))for reply in replies]
        result.append(dict(example=q["example"],mode=q["mode"],n=len(x),before=both[0],after=both[1],
                       input=key(x),patch=key(q["patch"]),origin=cost["receipt"]))
        print(q["example"],q["mode"],both)
    seal(OUT/"example-replay.json",dict(source=sha(__file__),unscored=True,results=result))


if __name__=="__main__":check()
