"""Evaluate already-frozen proposals in the restricted guest and attribute search vs selection misses."""
from collections import Counter,defaultdict
import time,sys,warnings
from forma import carry,lab,concepts as c,unified_search as u
from .carry_data import OUT,LOCAL
from .common_guest import measure
from .focus_grade import pairs
from forma.paths import *
STEPS=(2,4,8)

def open_trial(folder,out):
    pin=read(out/"split.json")
    frozen={};profiles={}
    for n in STEPS:
        fp=read(out/f"freeze-{n}.json")
        f=folder/f"states-{n}.json"
        require(fp["choices"]==sha(f)and fp["contract"]==sha(out/"split.json")and fp["stamp"]==carry.version(),"Freeze")
        frozen[n]=read(f);profiles[n]=fp["times"]
    require(pin["hidden"]==sha(folder/"later.json")and pin["shown"]["8"]==sha(folder/"visible-8.json"),"Changed evidence")
    cases=read(folder/"visible-8.json");later=read(folder/"later.json")
    require(all(set(m)==set(cases)==set(later)for m in frozen.values()),"Missing case")
    return cases,later,frozen,profiles

def run(folder,out,part):
    warnings.simplefilter("ignore");t=time.perf_counter()
    cases,later,frozen,profiles=open_trial(folder,out)
    tasks=[];possibilities={};meta={}
    for k in sorted(cases)[part::4]:
        rows=cases[k]+later[k]["rows"];proposals=set();possible={};tested={}
        for n in STEPS:
            for tag,item in frozen[n][k].items():
                require(item["state"]["evidence"]==key(rows[:n]),"Changed observation")
                require(item["stats"]["cost"]<=carry.CAP,"Too much work")
                if item["proposal"]:proposals.add(item["proposal"])
                possible[n,tag]=[]
                for code in item["state"]["live"]:
                    h=key(code)
                    if h not in tested:
                        term=c.Term.read(code)
                        tested[h]=u.print_program(term,len(rows[0][0]))if carry.counterexample(term,rows)is None else None
                    if tested[h]:
                        possible[n,tag].append(tested[h])
                        proposals.add(tested[h])
        possibilities[k]=possible
        for p in sorted(proposals):
            try:lab.limits(p,"compute")
            except (ValueError,SyntaxError,RecursionError):continue
            tasks.append((k,p,rows))
    table,receipts=measure(tasks)
    for k,poss in possibilities.items():
        def flags(p):return table.get((k,p),[])
        def good(p):return bool(flags(p)and all(flags(p)))
        r=later[k]
        meta[k]=dict(varying=r["varying"],fresh=r["fresh"],source=r["source"],n=len(r["rows"]),rounds={})
        for n in STEPS:
            current={}
            for tag,item in frozen[n][k].items():
                p=item["proposal"];f=flags(p)
                opts=sorted(set(key(s)for s in poss[n,tag]if good(s)))
                current[tag]=dict(ok=good(p),tail=bool(f and all(f[8:])),published=bool(f and all(f[:n])),
                    offered=bool(p),possible=bool(opts),solutions=opts,source=item["source"],stats=item["stats"],
                    choice=key(p)if p else None,seconds=profiles[n][k][tag])
            meta[k]["rounds"][str(n)]=current
    print(part,len(tasks),round(time.perf_counter()-t,1),seal(out/f"check-{part}.json",dict(script=sha(__file__),
        source=sha(out/"freeze-8.json"),proof=receipts,data=seal(folder/f"grade-{part}.json",meta))))

def aggregate(tasks):
    result=dict(n=len(tasks))
    for n in ("2","4","8"):
        cases=[v["rounds"][n]for v in tasks]
        counts={}
        for tag in carry.POLICIES:
            group=[a[tag]for a in cases];z=Counter()
            for item in group:
                for k in ("ok","offered","possible","tail","seconds"):z[k]+=item[k]
                z["wrong"]+=item["offered"]and not item["ok"]
                z["hidden_miss"]+=item["possible"]and not item["ok"]
                z["no_survivor"]+=item["offered"]and not item["possible"]
                z["missing"]+=not item["offered"]
                z["print_failure"]+=item["offered"]and not item["published"]
                z[item["source"]+"_wins"]+=item["ok"]
                z["built_wins"]+=item["ok"]and item["stats"]["built"]
                z.update(item["stats"])
            counts[tag]=dict(z)
            if tag!="scratch":
                counts[tag]["paired"]=pairs([r["ok"]for r in group],[r["scratch"]["ok"]for r in cases])
                counts[tag]["rescued"]=sum(a[tag]["possible"]and not a["scratch"]["possible"]for a in cases)
                counts[tag]["lost"]=sum(a["scratch"]["possible"]and not a[tag]["possible"]for a in cases)
        result[n]=counts
    for tag in carry.POLICIES:
        early=[set(t["rounds"]["2"][tag]["solutions"])|set(t["rounds"]["4"][tag]["solutions"])for t in tasks]
        final=[set(t["rounds"]["8"][tag]["solutions"])for t in tasks]
        result["8"][tag]["previously_available"]=sum(bool(b)for b in early)
        result["8"][tag]["forgot_all_good"]=sum(bool(a)and not b for a,b in zip(early,final))
        result["8"][tag]["lost_old_programs"]=sum(len(a-b)for a,b in zip(early,final))
    return result

def report(folder,out):
    allrows={};bills=Counter()
    for part in range(4):
        pin=read(out/f"check-{part}.json");f=folder/f"grade-{part}.json"
        require(sha(f)==pin["data"]and sha(__file__)==pin["script"],"Changed result")
        allrows.update(read(f))
        for r in pin["proof"]:bills.update({k:r[k]for k in ("functions","unknown","batches")})
    groups=defaultdict(list)
    for k,r in allrows.items():
        groups["all"].append(r)
        if r["varying"]:groups["changing"].append(r)
        if r["fresh"]:groups["disjoint"].append(r)
        if r["n"]>=20:groups["long"].append(r)
        groups[r["source"][0]].append(r)
    result={label:aggregate(rows)for label,rows in groups.items()}
    for n in ("2","4","8"):
        print(n,[(k,v["ok"],v["wrong"],v["possible"],v.get("forgot_all_good"))for k,v in result["all"][n].items()])
    print(seal(out/"scores.json",dict(script=sha(__file__),groups=result,cost=bills,held=sum(r["n"]for r in allrows.values()),
              ledger=seal(out/"ledger.json",allrows))))
if __name__=="__main__":
    folder,out=(LOCAL,OUT)if sys.argv[1]=="new"else (LOCAL/"replay",OUT/"replay")
    if sys.argv[2]=="report":report(folder,out)
    else:run(folder,out,int(sys.argv[2]))
