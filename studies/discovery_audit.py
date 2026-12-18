"""Cross-check independence, resource bounds, exact replay and evidence ownership locally."""
from .discovery_sources import *
from .focus_grade import pairs
from collections import Counter
import re,sys,platform

def audit():
    def pin(name):return read(OUT/(name+".json"))
    def raw(name):return read(LOCAL/(name+".json"))
    def check(name,field,artifact):
        require(pin(name)[field]==sha(artifact),f"Changed {artifact}")
    for name,tag,f in [("fit","data","fit"),("library","weights","library"),("library","logs","traces"),
            ("split","visible","visible"),("split","hidden","hidden"),("split","queries","queries"),
            ("freeze","choices","answers"),("experience","library","expanded"),("tables","shown","t-shown"),
            ("tables","test","t-test"),("tables","queries","t-queries"),("t-initial","results","t-initial"),
            ("t-revised","results","t-revised"),("t-response","replies","t-response"),("risk-freeze","output","certainty"),
            ("intent-freeze","choices","intent"),("manual","held","m-held"),("speed","extra","extra"),
            ("tails","details","tail-results"),("control-freeze","data","control"),("table-control-freeze","choices","t-control")]:
        check(name,tag,LOCAL/(f+".json"))
    for name,field,file in [("fit","contract","studies/DISCOVERY.md"),("freeze","contract","studies/DISCOVERY_COST.md"),
            ("experience","contract","studies/DISCOVERY_TABLES.md"),("library","engine","forma/discover.py"),
            ("freeze","runtime","forma/assemble.py"),("t-initial","engine","forma/compiled_discovery.py"),
            ("experience","engine","forma/experience_ops.py"),("demo","code","forma/discovery_agent.py"),
            ("intent-freeze","engine","forma/intent_bridge.py"),("refit","engine","forma/learn_ops.py")]:
        check(name,field,HOME/file)
    for i in range(4):
        check(f"guest-{i}","checks",LOCAL/f"grades-{i}.json")
        check(f"table-{i}","details",LOCAL/f"t-graded-{i}.json")
    for mode in ("fixed","active"):
        check(f"revisions-{mode}","answers",LOCAL/f"changed-{mode}.json")
    check("scores","ledger",OUT/"ledger.json")
    check("fit","archive",path(1));check("split","archive",path(0))
    fit=raw("fit");v=raw("visible");h=raw("hidden");questions=raw("queries");plan=raw("answers")
    trained={key(r)for t in fit.values()for r in t};seen={key(x)for t in fit.values()for x,y in t}
    first={};fresh=set();overlap=0
    for i,shown in v.items():
        rows=shown+h[i]
        require(not trained&{key(r)for r in rows},"Repeated training observation")
        require(len(set(key(x)for x,y in rows))==len(rows),"Reused input")
        if not any(key(x)in seen for x,y in rows):fresh.add(i)
        if i in questions:
            require(len(questions[i])<len(h[i])and questions[i]==[x for x,y in h[i][:len(questions[i])]],"No untouched call")
        for t,b in plan[i]["work"].items():
            require(b["attempts"]<=(420 if t=="old"else int(re.search("[0-9]+",t)[0])),"Budget")
    for arm in ("fixed","active"):
        replies=raw("reply-"+arm)
        for k,r in replies.items():
            idx=0 if arm=="fixed"else plan[k]["initial"]["query"]
            require(r==h[k][idx]and idx<len(questions[k]),"Reply mismatch")
    scores=pin("ledger")
    independent=[r for r in scores if r["id"]in fresh]
    first=dict(n=len(independent),learned=sum(r["passed"]["learn1200"]for r in independent),
        base=sum(r["passed"]["base1200"]for r in independent))
    wider={k:flag for i in range(4)for k,flag in pin(f"wider-{i}")["scores"].items()}
    require(set(wider)==set(v),"Incomplete control")
    first.update(wider_total=sum(wider.values()),wider_work=sum(r["attempts"]for r in raw("extra").values()),
                 paired_vs_wide=pairs([r["passed"]["learn1200"]for r in scores],[wider[r["id"]]for r in scores]))
    seen.update(key(x)for t in [*v.values(),*h.values()]for x,y in t)
    tables=raw("t-shown");rest=raw("t-test");qs=raw("t-queries");arms=raw("t-initial")
    response=raw("t-response")
    for k,t in tables.items():
        require(not seen&{key(x)for x,y in t+rest[k]},"Transfer input overlap")
        require(len(qs[k])<len(rest[k])and len(t)==2,"No final check")
        for arm in arms[k].values():require(arm["attempts"]<=1200*len(t[0][1]),"Column budget")
        ix=arms[k]["expanded"]["question"]
        if ix is not None:require(ix<len(qs[k])and response[k]==rest[k][ix],"Invalid reply")
        else:require(k not in response,"Unexpected reply")
    tails=raw("tail-results")
    survived=sum(r["calls"]for r in tails.values()if r["methods"]["revised"]["whole"])
    tablechecks={k:t for i in range(4)for k,t in raw(f"t-graded-{i}").items()}
    def ok(t,tag):return bool(t["grades"][tag]["whole"]and all(t["grades"][tag]["whole"]))
    comparison=pairs([ok(t,"expanded")for t in tablechecks.values()],[ok(t,"basic")for t in tablechecks.values()])
    info=dict(clean_inputs=first,tail_rows_passing_tables=survived,whole_table_pairs=comparison,
         extra_guest=sum(pin(f"tail-proof-{i}")["n"]for i in range(4)),active_release=False)
    print(info)
    print(seal(OUT/"audit.json",info))
    files=[*HOME.glob("forma/discover*.py"),*HOME.glob("studies/discovery*.py"),
           *HOME.glob("studies/DISCOVERY*.md"),*HOME.glob("examples/routes/*.py"),
           *(HOME/("forma/"+m+".py")for m in ("compiled_discovery","assemble","experience_ops","intent_bridge","learn_ops","lab")),
           *LOCAL.glob("*.*"),*OUT.glob("*.json")]
    for f in files:
        if f.suffix==".py":compile(f.read_bytes(),str(f),"exec")
    hashes={p.relative_to(HOME).as_posix():sha(p)for p in files if p.is_file()and p!=OUT/"manifest.json"}
    print(len(hashes),seal(OUT/"manifest.json",dict(files=hashes,python=sys.version,platform=platform.platform())))
if __name__=="__main__":audit()
