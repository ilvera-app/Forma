from .common_guest import primary
from .common_sources import *
from forma import unified_boundary as boundary
from collections import Counter

def main():
    cards=primary("primary");shown=read(LOCAL/"visible.json");rows={}
    details=read(OUT/"primary-details.json")["all"]
    success={r["id"]:r["ok"]["student"]for r in details}
    counts=Counter()
    for i,record in cards.items():
        obs=shown[i];s=record["student"]
        if not s or not boundary.domain(obs):continue
        counts["eligible"]+=1
        check=boundary.translation(s,obs)
        if check:
            counts["translated"]+=1
            if check["covered"]:
                counts["covered"]+=1
                counts["also_solved"]+=success[i]
        witnesses=[]
        for tag in ("base","short"):
            if not record[tag]:continue
            w=boundary.disagreement(obs,s["text"],record[tag]["text"])
            if w:witnesses.append(dict(w,against=tag))
        if any(w["status"]=="different"for w in witnesses):counts["disagreement"]+=1
        rows[i]=dict(translation=check,witnesses=witnesses)
    print(counts,seal(OUT/"math.json",dict(script=sha(__file__),engine=sha(boundary.__file__),
        counts=counts,evidence=seal(LOCAL/"math.json",rows))))
if __name__=="__main__":main()
