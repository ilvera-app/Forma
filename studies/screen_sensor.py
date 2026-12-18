"""Produce a content-addressed perception archive with no ratings."""
import sys
import time
import numpy as np

from . import sight,screens
from .screens import LOCAL,OUT
from forma.mind import pack
from forma.paths import key,require,sha,seal,read


def cache():
    started=time.perf_counter()
    pins=sight.stamp()
    table=screens.roster()
    table=[row for row in table if row["file"]]
    groups={}
    length=14
    for j in range(0,len(table),length):
        batch=table[j:j+length]
        if not all(screens.file(t["id"]).is_file()for t in batch):continue
        fingerprint=key([[s["id"],s["file"]["digest"]]for s in batch])
        folder=LOCAL/"encoded"/pins
        path=folder/(str(j)+".npz")
        metadata=folder/(str(j)+".json")
        if not metadata.is_file():
            assert all(sha(screens.file(t["id"]))==t["file"]["digest"]for t in batch)
            x=sight.collect([screens.file(t["id"]).read_bytes()for t in batch])
            require(all(len(t)==len(batch)and np.isfinite(t).all()for t in x.values()),"Invalid measurement")
            pack(path,**x,ids=np.asarray([s["id"]for s in batch]))
            seal(metadata,dict(code=pins,inputs=fingerprint,results=sha(path)))
        card=read(metadata)
        require(card["code"]==pins and card["inputs"]==fingerprint and sha(path)==card["results"],
            "Different perception input")
        groups[j]=sha(path)
        if j%(length*5)==0:print(j,round(time.perf_counter()-started,1),flush=True)
    ready=len(groups)==(len(table)+length-1)//length
    print(len(groups),"ready",ready,pins,flush=True)
    if ready:
        require(pins==sight.stamp(),"Encoder changed")
        print(seal(OUT/"perception.json",dict(source=sha(OUT/"source.json"),groups=groups,
              sensor=pins,script=sha(__file__))))


def signals(split):
    pin=read(OUT/"perception.json")
    require(pin["source"]==sha(OUT/"source.json")and pin["sensor"]==sight.stamp(),"Invalid encoder")
    requested=[r["id"]for r in screens.ids(split)]
    eligible=set(requested)
    source={}
    for j,hashcode in pin["groups"].items():
        p=LOCAL/"encoded"/pin["sensor"]/(j+".npz")
        require(sha(p)==hashcode,"Perception archive changed")
        with np.load(p,allow_pickle=False)as data:
            arrays={k:data[k]for k in data.files if k!="ids"}
            for i,n in enumerate(data["ids"]):
                if n in eligible:
                    require(n not in source,"Screen repeated")
                    source[n]={k:v[i]for k,v in arrays.items()}
    require(set(source)==eligible,"Missing view")
    return {k:np.stack([source[n][k]for n in requested])for k in arrays}


if __name__=="__main__":
    cache()
