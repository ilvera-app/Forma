from .discovery_sources import *
from forma import lab
from .focus_grade import pairs
from collections import Counter
import time,ast

def table_program(programs):
    if not all(programs):return None
    outputs=[ast.parse(p).body[0].body[0].value for p in programs]
    return "def compute(x0):\n    return "+ast.unparse(ast.List(elts=outputs,ctx=ast.Load()))+"\n"

def replay(programs,cases):
    outcome={p:[]for p in programs}
    proof=[]
    if not programs:return outcome,proof
    for start in range(0,len(cases),33):
        args=[[lab.literal(a)for a in x]for x,y in cases[start:start+33]]
        replies,receipt=lab.execute(programs,"compute",args,mode="exact",exact_types=True,size=12)
        proof.append(receipt)
        for t,r in zip(programs,replies,strict=True):
            require(r.source==digest(t.encode())and key(r.calls)==key(args),"Changed program")
            values=[v["value"]if v["ran"]else None for v in r.results]
            outcome[t].extend(values if len(values)==len(args)else [None]*len(args))
    return outcome,proof

def work(part):
    pin=read(OUT/"tables.json")
    for tag in ("initial","revised"):
        meta=read(OUT/f"t-{tag}.json")
        require(sha(LOCAL/f"t-{tag}.json")==meta["results"]and meta["tables"]==sha(OUT/"tables.json"),"Changed choices")
    for tag in ("shown","test","queries"):
        require(sha(LOCAL/f"t-{tag}.json")==pin[tag],"Changed inputs")
    obs=read(LOCAL/"t-shown.json");hidden=read(LOCAL/"t-test.json");queries=read(LOCAL/"t-queries.json")
    initial=read(LOCAL/"t-initial.json");new=read(LOCAL/"t-revised.json")
    require(set(obs)==set(hidden)==set(initial)==set(new),"Missing table")
    receipts=[];out={};t=time.perf_counter()
    for idx,k in enumerate(sorted(obs)[part::4]):
        cases=obs[k]+hidden[k]
        methods={**initial[k],"revised":new[k]}
        fields={tag:[q["source"]if q else None for q in r["chosen"]]for tag,r in methods.items()}
        tables={tag:table_program(ps)for tag,ps in fields.items()}
        programs=sorted(set(p for values in fields.values()for p in values if p)|set(p for p in tables.values()if p))
        results,proof=replay(programs,cases);receipts.extend(proof)
        def compare(p,j):
            if not p:return []
            return [observed==lab.literal(y if j is None else y[j])for observed,(x,y)in zip(results[p],cases,strict=True)]
        grades={tag:dict(columns=[compare(p,j)for j,p in enumerate(ps)],whole=compare(tables[tag],None))for tag,ps in fields.items()}
        out[k]=dict(width=len(cases[0][1]),calls=len(cases),drop=len(queries[k]),
                 varying=[len(set(y[j]for x,y in cases))>1 for j in range(len(cases[0][1]))],grades=grades)
        if idx%5==0:print(part,idx,round(time.perf_counter()-t,1),flush=True)
    print(seal(OUT/f"table-{part}.json",dict(script=sha(__file__),revised=sha(OUT/"t-revised.json"),
          details=seal(LOCAL/f"t-graded-{part}.json",out),runs=receipts)))

def report():
    tasks={};counts=Counter()
    for i in range(4):
        pin=read(OUT/f"table-{i}.json");f=LOCAL/f"t-graded-{i}.json"
        require(pin["details"]==sha(f)and pin["script"]==sha(__file__),"Changed scores")
        tasks.update(read(f))
        for r in pin["runs"]:counts.update({k:r[k]for k in ("versions","unknown","observed")})
    first=read(LOCAL/"t-initial.json");revised=read(LOCAL/"t-revised.json")
    bank=read(LOCAL/"expanded.json")
    def good(flags,drop):return bool(flags and all(flags[:2])and all(flags[2+drop:]))
    result={};cols={};table_pairs={}
    for tag in ("basic","trained","expanded","revised"):
        c=Counter();right=[];per_table=[]
        for k,r in tasks.items():
            card=r["grades"][tag]
            c["tables"]+=1
            c["whole"]+=good(card["whole"],0);c["whole_final"]+=good(card["whole"],r["drop"])
            c["table_offers"]+=bool(card["whole"])
            decision=revised[k]if tag=="revised"else first[k][tag]
            c["attempts"]+=decision.get("attempts",decision.get("extra",0))
            c["assembly"]+=decision.get("alignment",0)
            hits=0
            for j,flags in enumerate(card["columns"]):
                c["fields"]+=1;c["variable"]+=r["varying"][j]
                c["offers"]+=bool(flags)
                ok=good(flags,0);hits+=ok;right.append(ok)
                c["passed"]+=ok;c["final"]+=good(flags,r["drop"])
                c["changing_ok"]+=ok and r["varying"][j]
                if ok and tag in ("expanded","revised"):
                    paths={bank[i]["origin"]for i in decision["chosen"][j]["macros"]}
                    for label in paths:c[label]+=1
            per_table.append(hits)
        result[tag]=c;cols[tag]=right;table_pairs[tag]=per_table
    comparisons={}
    for tag in ("basic","trained","expanded"):
        a=table_pairs["expanded"];b=table_pairs[tag]
        comparisons[tag]=dict(fields=pairs(cols["expanded"],cols[tag]),more=sum(x>y for x,y in zip(a,b)),
                              less=sum(x<y for x,y in zip(a,b)))
    print(result,comparisons,counts)
    print(seal(OUT/"table-scores.json",dict(groups=result,paired=comparisons,counts=counts,
       requests=len(read(LOCAL/"t-response.json")),actions=Counter(a for v in revised.values()for a in v["actions"]))))
if __name__=="__main__":report()if sys.argv[1]=="report"else work(int(sys.argv[1]))
