"""Keep two indistinguishable question sets under distinct observation owners.

The initial split by question alone detected a collision in the fit data and
stopped rather than overwriting either producer. Source measurement is pinned
separately. Never use an owner's identity as a prediction feature.
"""
from __future__ import annotations

import sys
from collections import Counter,defaultdict

from forma.paths import read,key,require,seal,sha
from .instruments import HOMEQ,OUT,WIDTH,profile

DATA=HOMEQ/"by_producer"


def divide(part):
    group=read(OUT/f"list-{part}.json")
    require(group["pin"]==profile(),"Different program family")
    pin=key(group)
    files={}
    causes=Counter()
    for worker in range(WIDTH):
        r=read(OUT/f"meters-{part}-{worker}.json")
        require(r["pin"]==pin,"Changed source")
        files.update(r["records"])
    seen=set()
    public=set()
    for before in ("fit","development"):
        if before==part:break
        other=read(OUT/f"owners-{before}.json")["items"]
        seen.update(r["identity"]for r in other)
        public.update(r["question"]for r in other)
    records=[]
    collisions=defaultdict(list)
    for row in group["items"]:
        if row["rejected"]:
            causes[row["rejected"]]+=1
            continue
        i=row["pos"]
        f=HOMEQ/"measured"/part/f"{i}.json"
        require(sha(f)==files[str(i)],"Corrupt call ledger")
        v=read(f)
        if v["reason"]:
            causes[v["reason"]]+=1
            continue
        pairs=v["pairs"]
        identity=key(sorted(map(key,pairs)))
        if identity in seen:
            causes["repeated measurement history"]+=1
            continue
        context=dict(examples=pairs[:3],queries=[x for x,y in pairs[3:13]])
        if key(context)in public:
            causes["repeat of earlier public evidence"]+=1
            continue
        seen.add(identity)
        dest=DATA/part
        token=key([row["uid"],sha(f)])
        records.append(dict(identity=identity,index=i,owner=token,
                  question=seal(dest/"inputs"/(token+".json"),context),
                  available=seal(dest/"instrument"/(token+".json"),dict(origin=sha(f),values=[y for x,y in pairs[3:13]])),
                  withheld=seal(dest/"sealed"/(token+".json"),pairs[13:]),source=sha(f)))
        collisions[key(context)].append(token)
    shared={k:v for k,v in collisions.items()if len(v)>1}
    require(len(set(t["owner"]for t in records))==len(records),"Duplicate producer")
    require(sum(causes.values())+len(records)==len(group["items"]),"Lost subject")
    print(part,len(records),len(shared),causes,seal(OUT/f"owners-{part}.json",
             dict(script=sha(__file__),pin=pin,items=records,excluded=causes,shared=shared)),flush=True)


def roster(part):
    f=OUT/f"owners-{part}.json"
    r=read(f)
    require(r["script"]==sha(__file__)and r["pin"]==key(read(OUT/f"list-{part}.json")),"Bad separation")
    return r["items"]


def load(part,row,group):
    what={"inputs":"question","instrument":"available","sealed":"withheld"}
    p=DATA/part/group/(row["owner"]+".json")
    require(row[what[group]]==sha(p),"Wrong measurement origin")
    return read(p)


if __name__=="__main__":
    for part in sys.argv[1:]:divide(part)
