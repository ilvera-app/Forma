"""Learn to retrieve anonymous computations by their effects on invented worlds."""
from __future__ import annotations

from collections import Counter,defaultdict
from functools import lru_cache
import random,itertools,sys,io
import numpy as np

from forma.concepts import *
from forma.interface import API
from forma.meaning import describe,signature,projector
from forma.paths import HOME,read,key,sha,seal,require,atomic,canonical,digest
from .extract import BASE,RESULT,STUDY

TAGS="itbrqwnp"
KIN={"i":INT,"t":TEXT,"b":BOOL,"r":REAL,**{v:ITEMS for v in "qwnp"}}
EXT={"indexes":((INT,),),"unique":(COLLECTION,),"power":(N,(INT,)),
     "integer":((INT,REAL,BOOL,TEXT),),"xor":((INT,),(INT,)),"intersect_bits":((INT,),(INT,)),
     "union_bits":((INT,),(INT,)),"map_each":(COLLECTION,KINDS),"keep_each":(COLLECTION,(BOOL,))}


def constraints(t,columns):
    """Cheap conservative rejection of incompatible arguments before experimentation."""
    if t.name=="input":
        if t.atom==14:return True
        return bool(columns[t.atom])
    if t.name=="literal":return True
    bounds=(API[t.atom].inputs if t.name=="interface"else
            OPS[t.name].inputs if t.name in OPS else EXT[t.name])
    for q,allowed in zip(t.args,bounds):
        if q.name=="input"and q.atom!=14:
            columns[q.atom].intersection_update(k for k in TAGS if KIN[k]in allowed)
        if q.name=="literal"and kind(q.atom)not in allowed:return False
        if not constraints(q,columns):return False
    return True


def generate(tags,seed,n=44):
    rng=random.Random(seed)
    alphabet="aaabCdEZ1 2.0#-,{}"
    def scalar(tag,j):
        if tag=="b":return bool(rng.getrandbits(1))
        if tag=="r":return round(rng.uniform(-10,16),2)
        if tag=="i":return rng.choice([rng.randint(-5,9),rng.randint(0,20),0,1,-1,2,rng.randint(3,10)])
        if j%5==1:return str(rng.randint(-9,33))
        if j%5==2:return rng.choice(alphabet)
        return "".join(rng.choices(alphabet,k=rng.randint(0,14)))
    out=[]
    for i in range(n):
        row=[]
        for k,t in enumerate(tags):
            if t in "qwnp":
                cell={"q":"i","w":"t","p":"b","n":"r"}[t]
                v=[scalar(cell,i+j)for j in range(rng.randint(0,9))]
            else:v=scalar(t,i)
            if i%7==3 and k and t==tags[0]:v=row[0]
            if i%5==4 and k and row[0]and tags[0]in "tqwnp" and t=={"t":"t","q":"i","w":"t","n":"r","p":"b"}[tags[0]]:
                v=rng.choice(row[0])
            row.append(v)
        out.append(tuple(row))
    return out


@lru_cache(maxsize=600)
def stimuli(tags):
    return generate(tags,"explore-"+tags)


def feasible(t):
    options=[set(TAGS)for q in t.uses]
    if not constraints(t,options):return
    for context in itertools.product(*(sorted(v)for v in options)):
        # No guesses about the semantics of unlike-type comparison.
        if t.name in {"equal","different"}and len(context)==2 and all(a.name=="input"for a in t.args) and context[0]!=context[1]:continue
        yield "".join(context)


def collect(t,tags):
    rows=[]
    replies=[]
    for x in stimuli(tags):
        try:y=t.solve(x)
        except (ValueError,TypeError,ArithmeticError,IndexError):continue
        rows.append(x)
        replies.append(y)
    if len(replies)<5:return
    out=signature(replies)
    if out in ("?","e")or len(set(map(canonical,replies)))<2:return
    # Some types appear only in empty inputs. Do not assign unsupported capabilities.
    if any(signature(v)!=s for s,v in zip(tags,zip(*rows))):return
    values=[]
    rng=random.Random("portraits-"+tags)
    for n in (4,6,9,16):
        ids=rng.sample(range(len(rows)),min(n,len(rows)))
        values.append(describe(tuple(zip(*(rows[i]for i in ids))),[replies[i]for i in ids]))
    return tags+out,np.asarray(values,"f")


def collect_all(shard):
    design=read(BASE/"design.json")
    require(design["index"]==sha(BASE/"fit.json")and read(BASE/"fit.json")["protocol"]==sha(STUDY),"Study changed")
    examples=defaultdict(list)
    tried=0
    for i,r in enumerate(design["forms"]):
        if i%4!=shard:continue
        t=Term.read(r["code"])
        for tags in feasible(t):
            tried+=1
            q=collect(t,tags)
            if q:examples[q[0]].append((i,q[1]))
    arrays={}
    for tag,group in examples.items():
        ids,rows=zip(*group)
        arrays[tag+"_ids"]=np.asarray(ids,"i")
        arrays[tag+"_examples"]=np.stack(rows).astype("f")
    stream=io.BytesIO()
    np.savez_compressed(stream,**arrays)
    path=BASE/f"observations-{shard}.npz"
    write(path,stream.getvalue())
    pin=dict(inputs=sha(BASE/"design.json"),trainer=sha(__file__),tried=tried,kept=sum(map(len,examples.values())),
             signatures=len(examples),evidence=sha(path),dependencies={q:sha(HOME/("forma/"+q+".py"))for q in ("concepts","interface","meaning","imagine")})
    print(shard,pin,flush=True)
    seal(path.with_suffix(".json"),pin)


def write(p,b):
    if p.exists():require(sha(p)==digest(b),"Retain earlier experiment")
    else:
        p.parent.mkdir(parents=True,exist_ok=True)
        with p.open("xb")as f:f.write(b)


def combine():
    data=read(BASE/"design.json")
    groups=defaultdict(list)
    pins=[]
    for shard in range(4):
        p=BASE/f"observations-{shard}.npz"
        meta=read(p.with_suffix(".json"))
        require(meta["inputs"]==sha(BASE/"design.json") and meta["trainer"]==sha(__file__)and meta["evidence"]==sha(p),"Pin changed")
        pins.append(meta)
        with np.load(p,allow_pickle=False)as f:
            for k in f.files:
                if k.endswith("_ids"):
                    tag=k.split("_")[0]
                    groups[tag].extend(zip(f[k],f[tag+"_examples"],strict=True))
    retained=sorted(set(int(i)for group in groups.values()for i,_ in group))
    mapping={i:j for j,i in enumerate(retained)}
    chosen=[data["forms"][i]for i in retained]
    params={}
    for tag in sorted(groups):
        identifiers,features=zip(*sorted(groups[tag],key=lambda q:q[0]))
        labels=np.array([mapping[v]for v in identifiers],dtype="i")
        raw=np.stack(features)
        mu,scale=projector(raw.reshape(-1,raw.shape[-1]),np.repeat(labels,raw.shape[1]))
        params[tag+"_idx"]=labels
        params[tag+"_mu"]=mu
        params[tag+"_scale"]=scale
        params[tag+"_anchors"]=np.clip((raw-mu)*scale,-6.,6.).astype("f")
    stream=io.BytesIO()
    np.savez_compressed(stream,**params)
    p=BASE/"effects.npz"
    write(p,stream.getvalue())
    measured=sum(a["kept"]for a in pins)
    info=dict(trainer=sha(__file__),weights=sha(p),inputs=sha(BASE/"design.json"),training=pins,forms=chosen,
              counts=dict(attempted_contexts=sum(a["tried"]for a in pins),measured=measured,prototypes=4*measured,signatures=len(groups),
              retained=len(retained),available=len(data["forms"]),
              compound=sum(sum(bool(q.args)for q in Term.read(a["code"]).parts())>1 for a in chosen)))
    seal(p.with_suffix(".json"),info)
    print(info["counts"],info["weights"],flush=True)


if __name__=="__main__":
    if sys.argv[1]=="collect":collect_all(int(sys.argv[2]))
    elif sys.argv[1]=="fit":combine()
