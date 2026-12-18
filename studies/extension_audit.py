"""Post-hoc control. Same extended operators, all online writes and retrieval disabled."""
from .extension_owner import *
from .growth_audit import equivalent,quotient
from .growth_worker import table
from forma.extended_algebra import Extended


def run(b,lock):
    lib=read(teacher.OUT/"language.json")
    composites={k for k,_,_ in lib["links"]}
    atoms={table(t) for t in lib["tables"] if key(t) not in composites}
    atoms.update(table(r["code"]["delta"])for r in lib["archive"]if r)
    result=[]
    for i in range(b,len(lock["suite"]),4):
        model=Extended(atoms)
        for j,r in enumerate(lock["suite"][i]["trials"]):
            m=r["machine"]
            d=dict(demos(i,j,m))
            p=model.answer(d,"static",lambda x:value(m,x))
            require(not model.exact and model.atoms==atoms and len(p["queries"])<=12,"Memory contamination")
            result.append(dict(i=i,j=j,row=p))
    seal(OUT/f"control{b}.json",dict(source=sha(__file__),rows=result))


def audit(lock):
    scores=read(OUT/"scores.json")
    c=Counter()
    for b in range(4):
        packet=read(OUT/f"control{b}.json")
        require(packet["source"]==sha(__file__),"Changed ablation")
        for record in packet["rows"]:
            i,j=record["i"],record["j"]
            m=lock["suite"][i]["trials"][j]["machine"]
            rows=read(OUT/f"batch{i}.json")["trials"][j]
            rows["frozen"]=record["row"]
            for name,p in rows.items():
                status=equivalent(m,p["code"])
                if name!="frozen":require(status==scores[12*i+j]["rows"][name]["status"],"Invalid grade")
                if p["route"]=="repair" and p["code"]:
                    for k,n in enumerate(("left","right")):
                        quotient(p["code"]["delta"],p["proof"][n],p["proof"]["projections"][k])
                require(all(value(m,x)==y and (not p["code"] or value(p["code"],x)==y)
                            for x,y in demos(i,j,m)+p["queries"]),"Bad measurements")
                c[name+"_"+status]+=1
                c[name+"_ns"]+=p["ns"]
                c[name+"_queries"]+=len(p["queries"])
    print(c)
    seal(OUT/"audit.json",dict(source=sha(__file__),totals=c))


if __name__=="__main__":
    lock=read(OUT/"before.json")
    require(lock["sources"]==sources(),"Different experiment")
    if sys.argv[1]=="grade":audit(lock)
    else:run(int(sys.argv[1]),lock)
