"""Isolated test preparation. Expose candidate inputs alone for the assisted condition."""
from forma.paths import read,seal,require,sha
from .focus_sources import LOCAL,OUT

if __name__=="__main__":
    require(sha(LOCAL/"later.json")==read(OUT/"data.json")["later"],"Changed evidence")
    queries={}
    for i,r in read(LOCAL/"later.json").items():
        rows=r["later"]
        if len(rows)>=3:queries[i]=[x for x,_ in rows[:min(6,len(rows)//2+len(rows)%2)]]
    print(len(queries),seal(OUT/"questions.json",dict(script=sha(__file__),
        inputs=seal(LOCAL/"questions.json",queries))))
