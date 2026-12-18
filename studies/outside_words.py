from forma.paths import *
from forma.transfer import phrase,language
from .outside import TEST,OUT
import numpy as np
import sys,re
def strings(name,desc):
    return [name.strip("_").replace("_"," "),re.split(r"(?<=[.!?])\s",desc)[0],desc]
def run(part):
    file=TEST/(part+".json")
    require(sha(file)==read(OUT/"data.json")["train"if part=="learn"else "roles"],"Changed data")
    items=read(file)
    model=language()
    cache={}
    n=0
    for a,b,c in items:
        name,desc=(a,b)if part=="learn"else (b,c)
        for t in strings(name,desc):
            f=TEST/"sensors"/(key(t)+".json")
            if not f.exists():seal(f,phrase(t,model).tolist())
            cache[key(t)]=sha(f)
        n+=1
        if n%100==0:print(n,flush=True)
    print(seal(OUT/("words-"+part+".json"),dict(procedure=sha(__file__),signals=cache)))
if __name__=="__main__":run(sys.argv[1])
