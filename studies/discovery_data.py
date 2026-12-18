"""Separate extraction from learning, with complete-table and exact row exclusion."""
from .discovery_sources import *
from collections import Counter,defaultdict
import re,ast
LOCK=HOME/"studies/DISCOVERY.md"

def supported(x,y):
    return type(x)is list and 1<=len(x)<=4 and all(type(t)is str and len(t)<=256 and t.isprintable()for t in [*x,y])

def unique(rows):
    by={}
    for x,y in rows:
        if not supported(x,y):continue
        if key(x)in by and by[key(x)][1]!=y:return []
        by[key(x)]=[x,y]
    return sorted(by.values(),key=lambda row:key(row[0]))

def fit():
    tasks={};seen=set()
    with zipfile.ZipFile(path(1))as z:
        for f in sorted(z.namelist()):
            if "/comp/2019/PBE_SLIA_Track/"not in f or not f.endswith(".sl"):continue
            raw=z.read(f).decode("utf8")
            table=[]
            for line in raw.splitlines():
                m=re.fullmatch(r'\s*\(constraint\s+\(=\s+\(f\s+((?:"[^"\\]*"\s*)+)\)\s+"([^"\\]*)"\s*\)\s*\)\s*',line)
                if m:table.append([re.findall('"([^"]*)"',m[1]),m[2]])
            rows=unique(table)
            if len(rows)<2 or key(rows)in seen:continue
            seen.add(key(rows))
            tasks[key(f)]=rows
    print(len(tasks),sum(map(len,tasks.values())),seal(OUT/"fit.json",dict(version=PINS[list(PINS)[1]],
       archive=sha(path(1)),script=sha(__file__),contract=sha(LOCK),data=seal(LOCAL/"fit.json",tasks))))

def test():
    require(sha(LOCK)==read(OUT/"fit.json")["contract"],"Contract")
    seen=set();blocked={key(r)for t in read(LOCAL/"fit.json").values()for r in t}
    visible={};hidden={};queries={};labels={};stats=Counter()
    with zipfile.ZipFile(path(0))as z:
        for f in sorted(z.namelist()):
            if "/Transformation.Text/"not in f or not f.endswith("/spec.json"):continue
            stats["all"]+=1
            cases=json.loads(z.read(f))["Examples"]
            rows=unique([(r["Input"],r["Output"])for r in cases])
            if len(rows)<3:stats["unsupported_or_few"]+=1;continue
            if any(key(r)in blocked for r in rows):stats["overlap"]+=1;continue
            if key(rows)in seen:stats["dup"]+=1;continue
            seen.add(key(rows))
            i=key(f)
            rows.sort(key=lambda t:key(["learn-v1",i,t[0]]))
            visible[i]=rows[:2];hidden[i]=rows[2:]
            labels[i]=f.split("/")[-2].split(".")[0]
            if len(rows)>=4:queries[i]=[x for x,y in rows[2:2+min(5,(len(rows)-2)//2)]]
            stats["kept"]+=1
    print(stats,len(queries),seal(OUT/"split.json",dict(stats=stats,script=sha(__file__),archive=sha(path(0)),
           contract=sha(LOCK),fit=sha(OUT/"fit.json"),visible=seal(LOCAL/"visible.json",visible),
           hidden=seal(LOCAL/"hidden.json",hidden),labels=seal(LOCAL/"labels.json",labels),
           queries=seal(LOCAL/"queries.json",queries))))
if __name__=="__main__":fit()if sys.argv[1]=="fit"else test()
