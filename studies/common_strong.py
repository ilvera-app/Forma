"""Reference-only process. Execute bounded, independently written methods inside the existing guest."""
import ast,sys,warnings,time
from collections import Counter
from .common_more import *
from .common_reference import generate
from forma import lab,concepts

def isolate(raw,n):
    try:
        tree=ast.parse(raw)
        cls=next(v for v in tree.body if isinstance(v,ast.ClassDef)and v.name=="Solution")
        fn=next(v for v in cls.body if isinstance(v,ast.FunctionDef)and not v.name.startswith("_")and len(v.args.args)==n+1)
        if fn.args.args[0].arg!="self"or fn.decorator_list:return
        if any(isinstance(v,ast.Name)and v.id=="self"for v in ast.walk(fn)):return
        fn.args.args=fn.args.args[1:]
        if ast.get_docstring(fn)is not None:fn.body=fn.body[1:]
        for v in ast.walk(fn):
            if isinstance(v,ast.arg):v.annotation=None
            if isinstance(v,ast.FunctionDef):v.returns=None
        imports=[v for v in tree.body if (isinstance(v,ast.ImportFrom)and v.module in lab.LIBRARIES and not v.level)
               or (isinstance(v,ast.Import)and all(a.name in lab.LIBRARIES for a in v.names))]
        source="from __future__ import annotations\n"+ast.unparse(ast.Module([*imports,fn],type_ignores=[]))+"\n"
        lab.limits(source,fn.name)
        return source,fn.name
    except (ValueError,SyntaxError,KeyError,StopIteration,TypeError,AttributeError,RecursionError):return

def small(v):
    if type(v)is list:return len(v)<=48 and all(small(a)for a in v)
    if type(v)is str:return len(v)<=96
    return abs(v)<=1000

def fetch(part):
    warnings.simplefilter("ignore");t=time.perf_counter()
    meta=read(OUT/"external.json")
    require(sha(LOCAL/"held.json")==meta["held"]and sha(LOCAL/"visible.json")==meta["visible"],"Changed")
    known=read(LOCAL/"visible.json");held=read(LOCAL/"held.json")
    ids=sorted(k for k,r in held.items()if r["source"]=="challenge"and len(known[k])==2)[part::4]
    with zipfile.ZipFile(path(0))as z:
        nums={re.sub(r"^\d+-","",f.split("/")[-1][:-5]):str(int(f.split("/")[-1].split("-")[0]))for f in z.namelist()
           if "/problems/"in f and re.match(r"\d+-.*\.json$",f.split("/")[-1])}
    stats=Counter();tasks=[];meta_rows=[]
    with zipfile.ZipFile(archive(0))as a,zipfile.ZipFile(archive(1))as b:
        index={f.split("/")[-1][:-3]:f for f in a.namelist()if f.endswith(".py")}
        index2={m[1]:f for f in b.namelist()if (m:=re.search(r"/solutions/(\d+)\. [^/]+/\1\.py$",f))}
        for k in ids:
            stats["all"]+=1
            r=held[k];slug=r["name"];num=nums.get(slug)
            if slug not in index or num not in index2:continue
            stats["both"]+=1
            n=len(known[k][0][0])
            p=isolate(a.read(index[slug]),n);q=isolate(b.read(index2[num]),n)
            if not p or not q or p[0]==q[0]:continue
            stats["isolated"]+=1
            cases=known[k]+r["rest"]
            if not all(small(x)for x,y in cases):continue
            extra=[x for x in generate(k,known[k],r["rest"])if small(x)][:26]
            if len(extra)<8:continue
            calls=[x for x,y in cases]+extra
            for src,name in (p,q):tasks.append((src,name,calls))
            meta_rows.append((k,cases,extra))
    print(part,stats,len(tasks),flush=True)
    records={};proof=[]
    for start in range(0,len(tasks),64):
        block=tasks[start:start+64]
        outputs,r=lab.group(block,size=12)
        proof.append(r)
        for (src,name,calls),out in zip(block,outputs,strict=True):
            require(out.source==digest(src.encode())and key(out.calls)==key(calls),"Wrong implementation")
        for j in range(0,len(outputs),2):
            k,examples,extra=meta_rows[(start+j)//2]
            left,right=outputs[j:j+2]
            if not all(len(z.results)==len(examples)+len(extra)and all(v["ran"]and concepts.same(v["value"],y)
                  for v,(x,y)in zip(z.results,examples))for z in (left,right)):continue
            stats["matched"]+=1
            good=[]
            for x,v,w in zip(extra,left.results[len(examples):],right.results[len(examples):]):
                if not(v["ran"]and w["ran"]):continue
                try:y=concepts.value(v["value"])
                except (ValueError,TypeError,ArithmeticError):continue
                if concepts.same(y,w["value"]):good.append([x,y])
            if len(good)<8:continue
            b=min(6,len(good)//2)
            records[k]=dict(owners=[left.source,right.source],help=good[:b],unseen=good[b:])
        print(start,stats["matched"],len(records),round(time.perf_counter()-t,1),flush=True)
    print(seal(OUT/f"strong-{part}.json",dict(script=sha(__file__),contract=sha(HOME/"studies/INDUCE_STRONG.md"),
          archives={r:[zipfile.ZipFile(archive(i)).comment.decode(),sha(archive(i))]for i,r in enumerate(MORE)},
          counts=stats,results=seal(LOCAL/f"strong-{part}.json",records),runs=proof)))

def combine():
    cases={}
    for part in range(4):
        pin=read(OUT/f"strong-{part}.json");f=LOCAL/f"strong-{part}.json"
        require(pin["results"]==sha(f)and pin["script"]==sha(__file__),"Changed checks")
        cases.update(read(f))
    require(sha(LOCAL/"primary.json")==read(OUT/"primary-freeze.json")["answers"],"No frozen primary")
    print(len(cases),sum(len(v["unseen"])for v in cases.values()),seal(OUT/"strong.json",dict(n=len(cases),primary=sha(OUT/"primary-freeze.json"),
       offered=seal(LOCAL/"strong-help.json",{k:v["help"]for k,v in cases.items()}))))
if __name__=="__main__":combine()if sys.argv[1]=="merge"else fetch(int(sys.argv[1]))
