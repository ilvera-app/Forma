"""Recheck version one, including equivalence across different output specifications."""
from __future__ import annotations

from collections import Counter
import itertools
from pathlib import Path
import random

from .motion import N,CACHE,OUT,access,oracle
from .motion_judge import physical
from forma import induction,motion,targets
from forma.concepts import Term,arg
from forma.paths import seal,sha,key,read,require


def audit():
    codes=read(OUT/"decisions.json")
    result=Counter()
    changed=Counter()
    different=[]
    for i in range(N):
        f=CACHE/"hidden"/(str(i)+".json")
        before=CACHE/"initial"/f"{i}.json"
        after=CACHE/"transfer"/f"{i}.json"
        specs=read(f)
        a,b=[physical(specs,k)for k in ("original","revised")]
        require(sha(before)==codes["submissions"]["initial"][i]and
                sha(after)==codes["submissions"]["transfer"][i],"Different answers")
        for phase,name,expected,raw in [("initial","learned",a,before),("second","transfer",b,after)]:
            row=read(raw)
            for label,reply in row["arms"].items():
                if not reply["unit"]:continue
                term=Term.read(reply["unit"]["term"])
                if term.name!="history":continue
                other=motion.unpack(term.atom)
                checked=motion.compare(other,expected)
                if phase=="second"and not motion.compare(a,b)["equivalent"]:
                    changed[label]+=int(checked["equivalent"])
            if not row["arms"][name]["unit"]:
                if phase=="second":
                    p=read(before)["arms"]["learned"]["unit"]
                    if not p:result["unavailable"]+=1
                    elif not any(motion.unpack(p["term"][2]).first):result["zero"]+=1
                    else:result["underdetermined_or_disagrees"]+=1
                continue
        if not motion.compare(a,b)["equivalent"]:
            changed["cases"]+=1
            prev=read(after)["arms"]["prior"]["unit"]
            if prev:
                seq=read(CACHE/"unseen"/f"{i}.json")
                t=Term.read(prev["term"])
                import forma.concepts as concepts
                observed=concepts.execute(t,[[w]for w in seq])
                changed["prior_finite"]+=int(observed is not None and
                     key(observed)==key([oracle(w,specs,"revised")for w in seq]))
        direct,later=access(i,sha(f))
        m,notes,_=induction.acquire(direct)
        old=read(before)
        result["cases"]+=1
        if not m:continue
        result["model"]+=1
        result["proved"]+=int(motion.compare(a,m)["equivalent"])
        if not old["arms"]["learned"]["unit"]or old["arms"]["learned"]["unit"]["term"]!=m.as_term(arg(0)).code:
            seq=read(CACHE/"unseen"/f"{i}.json")
            unit=targets.Unit("prediction",("events",),m.as_term(arg(0)),tuple([w]for w in seq))
            (observed,),receipt=targets.guest().evaluate([unit])
            correct=[oracle(w,specs,"original")for w in seq]
            require(key(observed)==key(correct),"Outside original target")
            different.append(dict(i=i,observations=notes["charged"],
                         earlier=old["experiments"]["charged"],updated=notes,term=m.tag,program=unit.text(),
                         execution=receipt,new_test=key(correct)))
        candidate=induction.project(m,later())
        result["transfer"]+=int(candidate is not None)
        result["transfer_proven"]+=int(candidate is not None and motion.compare(candidate,b)["equivalent"])
    print(result,changed,len(different),flush=True)
    print(seal(OUT/"recheck.json",dict(version=sha(induction.__file__),old=sha(OUT/"decisions.json"),
                  repeat=result,initial_different_cases=changed,new=different,code=sha(__file__))),flush=True)


if __name__=="__main__":audit()
