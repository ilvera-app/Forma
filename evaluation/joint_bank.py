"""Cache public simulator answers. A candidate may only observe answers to paid probes."""
from discovery.joint_guest import test_many,passed
from discovery.joint_python import mutations,patch
from discovery.joint_core import D,P
from forma.paths import *
from concurrent.futures import ProcessPoolExecutor
import ast,sys,secrets,random
F=P/"human"
R=D/"human"
def catalogue(v):
    src=v["declaration"]+v["buggy_solution"]
    options=[]
    for e in mutations(src):
        if e["lo"]<len(v["declaration"]):continue
        try:ast.parse(patch(src,[e]))
        except SyntaxError:continue
        options.append(e)
    options.sort(key=lambda e:(-e["weight"],key(e)))
    return src,options[:128]
def design():
    hashes=[sha(p)for p in [__file__,HOME/"discovery/joint_guest.py",HOME/"discovery/joint_python.py",F/"public.json",F/"private.json",F/"origin.json"]]
    file=R/"bank2.json"
    if not file.exists():
        seed=secrets.randbits(51)
        jobs=list(range(164))
        random.Random(seed).shuffle(jobs)
        seal(file,dict(files=hashes,seed=seed,jobs=jobs))
    p=read(file)
    require(p["files"]==hashes,"changed")
    return p
def simulate(i):
    f=F/"bank2"/f"{i}.json"
    if f.exists():return sha(f)
    v=read(F/"public.json")[i]
    src,options=catalogue(v)
    baseline=test_many([src],v["example_test"],v["entry_point"])[0]
    results=[]
    if baseline and not passed(baseline):
        for j in range(0,len(options),48):
            out=test_many([patch(src,[e])for e in options[j:j+48]],v["example_test"],v["entry_point"])
            results.extend([None if r is None else [r[0],r[2]]for r in out])
    return seal(f,dict(baseline=baseline,answers=results,actions=key(options)))
if __name__=="__main__":
    p=design()
    with ProcessPoolExecutor(4)as pool:
        hashes=list(pool.map(simulate,range(164)))
    seal(R/"public-lock.json",dict(spec=key(p),bank=hashes))
