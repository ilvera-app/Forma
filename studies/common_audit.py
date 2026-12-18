"""Cross-check provenance and separation of the mixed studies."""
from .common_sources import *
from .common_guest import oracle,primary
from .common_verify import items
from forma import concepts as c,unified
from collections import Counter
import platform

def audit():
    def pin(name):return read(OUT/(name+".json"))
    def raw(name):return read(LOCAL/(name+".json"))
    def check(name,k,target):require(pin(name)[k]==sha(target),f"Changed {target}")
    for name,k,t in [("classroom","examples","fit"),("external","visible","visible"),("external","held","held"),
          ("teacher","trace","trace"),("memory","model","memory"),("active","answers","active"),
          ("reflect","results","reflection"),("intervention","answers","intervention")]:
        check(name,k,LOCAL/(t+".json"))
    for name,k,f in [("classroom","contract","studies/INDUCE.md"),("teacher","engine","forma/unified_search.py"),
        ("teacher","script","studies/common_teacher.py"),("memory","engine","forma/unified_memory.py"),
        ("memory","features","forma/unified_rank.py"),("selector","script","studies/common_fit.py"),
        ("selector","model","state/common/survival.npz"),("active","runtime","forma/unified_inquiry.py"),
        ("reflect","engine","forma/unified_reflect.py"),("math","engine","forma/unified_boundary.py"),
        ("demo","code","forma/unified_trial.py")]:
        check(name,k,HOME/f)
    fit=raw("fit");obs=raw("visible");held=raw("held")
    blocked={key(row)for case in fit.values()for row in case}
    require(set(obs)==set(held),"Missing subject")
    for k,v in obs.items():
        rows=v+held[k]["rest"]
        require(not blocked.intersection(map(key,rows))and len(set(key(x)for x,y in rows))==len(rows),"Exposure")
    for i in range(4):
        pin_i=pin(f"fold-{i}")
        excluded=sorted(fit)[i::4]
        require(key(excluded)==pin_i["excluded"]and set(pin_i["subjects"])<=set(excluded),"Folds")
        check(f"fold-{i}","training",LOCAL/f"rank-{i}.npz")
        for mode in ("primary","single","assisted"):
            check(f"{mode}-check-{i}","checked",LOCAL/f"{mode}-flags-{i}.json")
        check(f"fresh-{i}","data",LOCAL/f"fresh-{i}.json")
        check(f"fresh-{i}","scores",LOCAL/f"fresh-scores-{i}.json")
    for mode in ("primary","single","assisted"):
        check(mode+"-freeze","engine",HOME/"forma/unified.py")
        check(mode+"-scores","items",OUT/(mode+"-details.json"))
        for task in primary(mode).values():
            require(task["stats"]["tried"]<=4000 and task["plain_cost"]["tried"]<=4000,"Cost violation")
    bank={**items(),**oracle()};active=raw("active")
    require(set(bank)==set(active),"Missing active")
    touched=0
    for i,v in bank.items():
        old=v["help"]+v["unseen"]
        ledger=active[i]["log"]
        require(len(ledger)<=6 and len({step["j"]for step in ledger})==len(ledger),"Question limit")
        for step in ledger:require(step["receipt"]==key(old[step["j"]]),"Wrong evidence")
        touched+=len(ledger)
    novel=0
    for part in range(4):
        for i,v in raw(f"fresh-{part}").items():
            earlier=obs[i]+held[i]["rest"]+bank[i]["help"]+bank[i]["unseen"]
            require(not set(key(x)for x,y in earlier)&set(key(x)for x,y in v),"Repeated input")
            novel+=len(v)
    case=pin("witness")
    require(case["source"]==active[case["task"]]["answer"]["text"]==(OUT/"subset_xor.py").read_text("utf8"),"Different witness")
    require(sum(len(r["terms"])for r in raw("trace").values())>0,"No lessons")
    answer=active[case["task"]]["answer"]["term"]
    require(not any(answer in r["terms"]for r in raw("trace").values()),"Previously discovered")
    print(seal(OUT/"audit.json",dict(script=sha(__file__),fit=len(fit),subjects=len(obs),exact_pair_overlap=0,
           fresh=novel,observations=touched,commit=False)))
    files=[*HOME.glob("forma/unified*.py"),*HOME.glob("studies/common*.py"),*HOME.glob("studies/INDUCE*.md"),
        *LOCAL.glob("*.*"),*OUT.glob("*.json"),OUT/"subset_xor.py",
        *(HOME/("forma/"+m+".py")for m in ("concepts","imagine","meaning","proof","python_edge","targets","fold","loop","lab"))]
    for f in files:
        if f.suffix==".py":compile(f.read_bytes(),str(f),"exec")
    hashes={p.relative_to(HOME).as_posix():sha(p)for p in files if p.is_file()and p!=OUT/"manifest.json"}
    print(len(hashes),seal(OUT/"manifest.json",dict(files=hashes,python=platform.python_version())))
if __name__=="__main__":audit()
