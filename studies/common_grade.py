from .common_guest import *
from .focus_grade import pairs
from collections import defaultdict,Counter
from forma import unified_search as u

def labels(k,rows):
    values=[v for x,y in rows for v in x+[y]]
    tags=[]
    if any(type(x)is list for x in values):tags.append("collections")
    if all(type(x)in (float,int)for x in values):tags.append("numerical")
    if any(type(x)is bool for x in values):tags.append("boolean")
    if any(type(x)is str for x in values):tags.append("text")
    if all(type(x)is not str for x in values):tags.append("no_text")
    if len(set(key(y)for x,y in rows))>1:tags.append("changing")
    return tags

def summary(rows):
    s=dict(n=len(rows))
    for mode in MODES:
        passed=[r for r in rows if r["ok"][mode]]
        s[mode]=dict(solved=len(passed),offered=sum(r["offer"][mode]for r in rows),
                     wrong=sum(r["offer"][mode]for r in rows)-len(passed))
        if mode!="old":
            for k in ("nested","new_composition","reused","loop","branch","loop_or_branch","novel","arith","collection"):
                s[mode][k]=sum(r[mode][k]for r in passed)
    for m in ("old","base","short"):
        s["against_"+m]=pairs([r["ok"]["student"]for r in rows],[r["ok"][m]for r in rows])
    return s

def report(mode):
    plans=primary(mode);extra=oracle();scores={};ledger=Counter()
    for part in range(4):
        f=LOCAL/f"{mode}-flags-{part}.json"
        pin=read(OUT/f"{mode}-check-{part}.json")
        require(sha(f)==pin["checked"]and pin["source"]==sha(OUT/f"{mode}-freeze.json"),"Changed results")
        scores.update(read(f))
        for receipt in pin["receipts"]:ledger.update({k:receipt[k]for k in ("functions","unknown","batches")})
    obs=read(LOCAL/"visible.json");held=read(LOCAL/"held.json")
    require(set(plans)==set(scores),"Missing scores")
    groups=defaultdict(list);costs=Counter()
    for k,item in plans.items():
        rows=obs[k]+held[k]["rest"]
        costs.update(attempts=item["stats"]["tried"],basic=item["plain_cost"]["tried"],old=item["old_cost"],
                 assessments=item.get("probes",0),guards=item["stats"]["guards"],effects=item["stats"]["effects"])
        flags=scores[k]
        def good(tag,kind):
            f=flags[tag]
            if not f:return False
            if kind=="public":return all(f[:len(rows)])
            if kind=="final":return all(f[:len(rows)]+f[len(rows)+len(extra[k]["help"]):])
            return all(f)
        detail=dict(id=k,source=held[k]["source"],name=held[k]["name"],confidence=item.get("confidence"),
                    offer={m:bool(item[m])for m in MODES})
        for m in MODES[1:]:
            p=item[m]
            if not p:continue
            names=set(p["names"])
            detail[m]=dict(nested=p["nested"],new_composition=p["new_composition"],reused=p["retrieved"],
                  loop=bool(names&u.BINDS),branch="choose"in names,loop_or_branch=bool(names&(u.BINDS|{"choose"})),
                  novel=not p["in_archive"],arith=bool(names&set("combine difference product quotient ratio remainder power".split())),
                  collection=bool(names&set("prefix suffix item order unique indexes total least greatest reverse count contains".split())))
        card=dict(detail,ok={m:good(m,"public")for m in MODES})
        groups["all"].append(card);groups[held[k]["source"]].append(card)
        if held[k]["fresh"]:groups["disjoint"].append(card)
        for tag in labels(k,rows):groups[tag].append(card)
        if k in extra:
            for tag in ("final","complete"):
                groups[tag].append(dict(detail,ok={m:good(m,tag)for m in MODES}))
            groups["aligned"].append(card)
    result={k:summary(v)for k,v in groups.items()}
    for tag in ("all","practice","challenge","complete","final"):
        if tag in result:
            r=result[tag]
            print(tag,r["n"],[(m,r[m]["solved"],r[m]["wrong"])for m in MODES])
    print(seal(OUT/f"{mode}-scores.json",dict(script=sha(__file__),groups=result,cost=costs,ledger=ledger,
        items=seal(OUT/f"{mode}-details.json",{k:groups[k]for k in ("all","complete","final")if k in groups}))))
if __name__=="__main__":report(sys.argv[1])
