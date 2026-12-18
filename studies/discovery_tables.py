"""An unopened task class, with row-level observations and disjoint inputs."""
from .discovery_sources import *
from collections import Counter

def split():
    pin=read(OUT/"experience.json")
    require(pin["contract"]==sha(HOME/"studies/DISCOVERY_TABLES.md"),"Changed protocol")
    blocked=set()
    for f in ("fit","visible","hidden"):
        for t in read(LOCAL/(f+".json")).values():
            blocked.update(x[0]for x,y in t if len(x)==1)
    public={};queries={};later={};seen=set();stats=Counter()
    def valid(s,limit):
        return type(s)is str and len(s)<=limit and s.replace("\t"," ").isprintable()
    with zipfile.ZipFile(path(0))as z:
        for f in sorted(z.namelist()):
            if "/Split.Text/"not in f or not f.endswith("/output.json"):continue
            y=json.loads(z.read(f))["Rows"]
            x=z.read(f.replace("output.json","input.txt")).decode("utf-8-sig").splitlines()
            stats["all"]+=1
            if len(x)!=len(y)or not y or len(set(map(len,y)))!=1 or not 1<=len(y[0])<=24:
                stats["shape"]+=1;continue
            table={};bad=False
            for v,w in zip(x,y):
                if not valid(v,512)or not all(valid(q,256)for q in w):continue
                if v in blocked:stats["removed"]+=1;continue
                if v in table and w!=table[v]:bad=True;break
                table[v]=w
            if bad or len(table)<4:stats["few_conflict"]+=1;continue
            sig=key(table)
            if sig in seen:stats["duplicate"]+=1;continue
            seen.add(sig)
            i=key(f)
            rows=[[[s],table[s]]for s in sorted(table,key=lambda s:key(["table-1",i,s]))[:66]]
            public[i]=rows[:2];later[i]=rows[2:]
            queries[i]=[u for u,v in later[i][:min(6,len(later[i])//2)]]
            stats["tables"]+=1;stats["fields"]+=len(y[0]);stats["hidden"]+=len(later[i])
    print(stats,seal(OUT/"tables.json",dict(stats=stats,script=sha(__file__),archive=sha(path(0)),
          experience=sha(OUT/"experience.json"),shown=seal(LOCAL/"t-shown.json",public),
          queries=seal(LOCAL/"t-queries.json",queries),test=seal(LOCAL/"t-test.json",later))))
if __name__=="__main__":split()
