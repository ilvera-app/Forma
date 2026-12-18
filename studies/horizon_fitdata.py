"""Train-only fitting tensors, separate validation and fixed corpus manifests."""
import os,sys,ast,math,random,json
from collections import defaultdict,Counter
from forma.paths import *
from forma.horizon_sense import CODE_WIDTH,TEXT_WIDTH,encode_code,surface,pad
from .horizon_sources import ROOT,OUT
import numpy as np
DATA=ROOT/"datasets"
MODEL=ROOT/"models"
T=ROOT/"teaching"


def prepare():
    block=set()
    for tag in ("validation","test"):
        block.update(read(DATA/(tag+".manifest"))["repos"])
    path=ROOT/"issues/learning.json"
    cases=read(path)
    tagged=[]
    for r in cases:
        if r["repo"].lower() in block:continue
        for p in r["paths"][:2]:
            if p.startswith("test")or "/test" in p:continue
            u,v=surface(r["brief"]),encode_code(p.replace("/", " "),"")
            if len(u)>2 and len(v)>1:tagged.append((u,v,key(r["id"])))
    p=DATA/"paths.npz"
    with p.open("xb")as f:
        np.savez(f,text=pad([x for x,y,k in tagged],TEXT_WIDTH).astype("uint16"),
                 code=pad([y for x,y,k in tagged],CODE_WIDTH).astype("uint16"),
                 group=np.array([int(k[:15],16)for x,y,k in tagged],dtype="int64"))
    seal(OUT/"paths.json",dict(input=sha(path),pairs=len(tagged),issues=len({k for x,y,k in tagged}),file=sha(p)))
    print("path supervision",len(tagged))


def load(path,h):
    require(sha(path)==h,"Changed arrays")
    with np.load(path,allow_pickle=False)as data:return {k:v for k,v in data.items()}


def load_corpus(tag):
    return load(DATA/(tag+".npz"),read(OUT/"data.json")["corpus"][tag]["files"])


def load_paths():
    return load(DATA/"paths.npz",read(OUT/"paths.json")["file"])


def load_behavior():
    return load(T/"practice.npz",read(OUT/"teaching.json")["file"])


if __name__=="__main__":prepare()
