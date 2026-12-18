from forma.paths import *
from forma import apprentice as a
from collections import Counter
import sys
ROOT=STATE/"unfamiliar"
OUT=HOME/"results"/"focus"
def run(folder):
    base=ROOT/folder
    pub=read(base/"visible.json");later=read(base/"reserved.json")
    record=read(base/"submissions.json")
    counts=Counter()
    log={}
    for k,r in pub.items():
        choices,n=a.search(r)
        passing=[]
        for t in choices:
            try:ok=all(a.same(t.call(x),y)for x,y in later[k]["rows"])
            except a.ERRORS:ok=False
            if ok:passing.append(t.source(len(r[0][0])))
        c=record[k][0]
        if not choices:reason="no match on visible"
        elif not passing:reason="no surviving choice"
        elif c["learned"]in passing:reason="selected surviving"
        else:reason="ranking or printing"
        counts[reason]+=1
        counts["tasks"]+=1
        if choices and 0<len(passing)<len(choices):counts["discriminating"]+=1
        log[k]=[len(choices),len(passing),reason]
    print(folder,counts,seal(OUT/("diagnosis-"+(folder or "first")+".json"),dict(counts=counts,items=log)))
if __name__=="__main__":run(sys.argv[1]if len(sys.argv)>1 else "")
