"""Independent arithmetic teacher. No transition tables, names or decompositions go to the learner."""
import random
from itertools import product
from forma.paths import *
from . import procedure_owner as old

OUT=HOME/"results/growth"


def universe():
    rng=random.Random(43781912)
    def draw(n):
        while True:
            v=[rng.randrange(n) for _ in range(4)]
            if any(v):return (n,v)
    return [[draw(n) for n in (2,3,5)] for _ in range(6)]


def define(parts,rng):
    size=1
    for m,_ in parts:size*=m
    mask=rng.randrange(1,(1<<size)-1)
    return (parts,mask)


def truth(task,word):
    pos=0
    for m,weights in task[0]:
        pos=pos*m+sum(i*j for i,j in zip(word,weights))%m
    return (task[1]>>pos)&1


def curriculum():
    rng=random.Random(24810531)
    return [define(parts,rng) for parts in universe()]


def observations():
    for task in curriculum():
        yield [[w,truth(task,w)] for w in product(range(14),repeat=4) if sum(w)<=13]


def prior():
    packets=[]
    for i in range(96):
        d=read(old.OUT/f"{i:02}.json")
        if not any(t["program"]for t in d["rows"].values()):packets.append((i,d["demonstrations"]))
    return packets


def training():
    return dict(archive=[pairs for i,pairs in prior()],bulk=list(observations()))
