"""Parent-only analysis, untrusted programs run solely in the existing WASI guest."""
from forma.paths import *
from intent_core.agent import proposals,observe,judge
from collections import Counter
import zlib,warnings,sys
from concurrent.futures import ProcessPoolExecutor
BASE=STATE/"field"
OUT=HOME/"results/field"

def tasks():
    rows=read(BASE/"public/issues.json")
    require(key(rows)==read(OUT/"data.json")["public"],"changed issues")
    return rows

def project(row):
    path=BASE/"public"/row["repo"].replace("/","_")/(row["base"]+".bin")
    require(sha(path)==row["digest"],"changed repository")
    return json.loads(zlib.decompress(path.read_bytes()))

def intake(i):
    warnings.simplefilter("ignore")
    row=tasks()[i]
    f=BASE/"intake"/f"{i:04}.json"
    if f.exists():return read(f)["stats"]
    files=project(row)
    result=[]
    c=Counter(n=1)
    try:
        p=proposals(row["brief"],files)
        if p:
            c["parsed"]=1
            v,why=observe(files,p)
            for plan,r in zip(p,v):
                status=judge(plan,r)
                result.append(dict(p=plan,r=r,status=status))
                if r and r.get("hit"):c["ran"]=1
                if status=="fail":c["fail"]=1
    except Exception as e:c[type(e).__name__]=1
    seal(f,dict(results=result,stats=c,uid=row["uid"]))
    return c
if __name__=="__main__":
    with ProcessPoolExecutor(5)as pool:
        a=Counter()
        for v in pool.map(intake,range(len(tasks()))):a.update(v)
    print(a)
