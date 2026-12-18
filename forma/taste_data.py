"""Learn from earlier recorded people. A response remains specific to its task.

These loading adapters use the verified local releases of the original studies.
Only the development tools import them. No rater's name is needed by the model.
"""
from __future__ import annotations

from itertools import combinations
from pathlib import Path
import sys
import zipfile

import numpy as np

from .experience import SAMPLES, record
from .paths import STUDY, HUMAN, MODELS, require, key, read, sha, save
from .taste import text_style, image_style, fit_hint, style_input, fit_views
from .mind import Lesson,pack


def source():
    if str(STUDY) not in sys.path:
        sys.path.insert(0,str(STUDY))


def ratings(domain):
    source()
    if domain=="visual":
        from repeated import setup
        x,y,panels,_,thumb,side,group,info=setup()
        values=x.astype(int)+y.astype(int)
        photos=thumb.reshape(len(thumb),12,16,3)*255
        styles=np.stack([image_style(photo) for photo in photos])
        category=np.zeros(len(styles),int)
        receipts=[sha(STUDY/"raw"/f) for f in ("responses.npz","visual-pages.npz")]
    elif domain=="code":
        from code_people import catalog,ZIP
        values,panels,category,_,_,group,side,info=catalog()
        items=[]
        with zipfile.ZipFile(ZIP) as z:
            for label in ("java","cuda","python"):
                names=sorted([f for f in z.namelist() if f.startswith(f"dataset/snippets/{label}/")
                              and f.endswith(".jsnp")],key=lambda s:int(Path(s).stem))
                items.extend([z.read(f).decode("utf8","replace")for f in names])
        styles=np.stack([text_style(t) for t in items])
        receipts=[sha(ZIP)]
    else:
        raise ValueError(domain)
    require(len(category)==len(side)==len(group)==len(styles)==values.shape[1],"Item alignment")
    require(not set(group[side==0])&set(group[side==1]),"Duplicate items crossed sides")
    a,b,c=panels
    require(len(set(a)|set(b)|set(c))==len(a)+len(b)+len(c)==len(values),"Observer leak")
    info.update(files=receipts,items=key(group.tolist()),sides_hash=key(side.tolist()),
                assignment=key([v.tolist() for v in panels]))
    return styles,values,category,group,side,panels,info


def comparisons(values,category,group,items,people,limit,seed):
    """Deterministic subsample of one person's distinct items. Keep ties in the file."""
    rng=np.random.default_rng(seed)
    for i in people:
        seen=np.flatnonzero(items & (values[i]>0))
        pairs=[(u,v) for u,v in combinations(seen,2) if category[u]==category[v] and group[u]!=group[v]]
        if not pairs:
            continue
        rng.shuffle(pairs)
        for u,v in pairs[:limit]:
            if rng.random()<.5:
                u,v=v,u
            yield int(i),int(u),int(v),int(np.sign(int(values[i,u])-int(values[i,v])))


def literary():
    source()
    from literary import material,label_task,duplicate_sets,T
    data=material()
    known,y=label_task(data)
    blocks=np.array([int(t["set_id"]) for t in data])
    overlap=duplicate_sets(data)
    # Earlier blocks yield priority to later ones for coincident pieces.
    keep=np.array([not any(blocks[j]>blocks[i] for j in adjacent)
                   for i,adjacent in enumerate(overlap)])
    items=[s for r in data for s in (r["text1"],r["text2"])]
    styles=np.stack([text_style(t) for t in items])
    people=np.array([np.flatnonzero(known[blocks==j].any(0)) for j in range(20)])
    require(len(np.unique(people))==people.size==60,"Readers crossed blocks")
    def pairs(allowed):
        return [(int(j),2*i,2*i+1,int(y[i,j])) for i in np.flatnonzero(keep&allowed)
                for j in np.flatnonzero(known[i])]
    summary=dict(removed=int((~keep).sum()),votes=int(known.sum()),files=[sha(T/"sources.json")],
                 split=key(blocks.tolist()),support="Disjoint texts, passages and observer blocks")
    return styles,pairs(blocks<14),pairs((blocks>=14)&(blocks<16)),pairs(blocks>=16),summary,overlap


def arena(part):
    file=HUMAN/"raw/learn.json"
    records=read(file)["code"]
    examples=[]
    for r in records:
        identifier=key([r["prompt"]])
        split="development" if int(identifier[:4],16)%5==0 else "fit"
        if part!=split:
            continue
        items=[r["a"],r["b"]]
        hints=[fit_hint(r["prompt"],text)for text in items]
        x=style_input("code",[text_style(t) for t in items],hints)
        y=r["label"]
        examples.append(Lesson("prefer","arena/"+identifier,x,[y,1-y],"comparison/"+str(r["id"]),2.))
    record(part,"arena",examples,dict(study="Arena coding",file=sha(file),groups="prompt"))


def views(domain,styles,pairs,counts):
    people,u,v,sign=pairs.T
    valid=sign!=0
    d=(styles[u]-styles[v])[valid]
    y=(sign[valid]==1).astype(int)
    hashes={}
    for count in counts:
        arrays=fit_views(d,people[valid],y,1009+count,count=count)
        filename=f"taste-{domain}" + ("" if count==50 else f"-{count}")+".npz"
        path=MODELS/filename
        pack(path,**arrays)
        hashes[filename]=sha(path)
    return hashes


def prepare(domain,counts=(50,)):
    if domain=="writing":
        styles,training,development,_,info,_=literary()
    else:
        styles,values,category,group,side,(a,b,c),info=ratings(domain)
        limit=6 if domain=="code" else 3
        training=list(comparisons(values,category,group,side==0,a,limit,2308))
        development=list(comparisons(values,category,group,side==0,b,limit,2309))
    pairs=np.asarray(training,dtype=np.int32)
    path=SAMPLES/f"train-views-{domain}.npz"
    used=np.unique(pairs[:,1:3])
    public=np.zeros_like(styles)
    public[used]=styles[used]
    pack(path,styles=public,pairs=pairs)
    hashes=views(domain,public,pairs,counts)
    print("perspectives",domain,len(training),len(used),flush=True)
    for part,rows in [("fit",training),("development",development)]:
        rng=np.random.default_rng(94517)
        selected=[k for k,r in enumerate(rows) if r[-1]]
        information=dict(**info,pairs=len(rows),ties=len(rows)-len(selected),
                         weights=hashes,fit=sha(path))
        rng.shuffle(selected)
        examples=[]
        for k in selected[:3400 if part=="fit" else 1200]:
            person,i,j,score=rows[k]
            x=style_input(domain,styles[[i,j]])
            y=int(score==1)
            examples.append(Lesson("prefer",f"{domain}/observer/{person}",x,[y,1-y],
                                   f"{domain}/{i}/{j}/{person}"))
        record(part,domain,examples,information)


if __name__=="__main__":
    for study in sys.argv[1:] or ("code","visual","writing","arena"):
        if study=="arena":
            for split in ("fit","development"):
                arena(split)
        elif study=="controls":
            for domain in ("code","visual","writing"):
                with np.load(SAMPLES/f"train-views-{domain}.npz",allow_pickle=False)as data:
                    print(domain,views(domain,data["styles"],data["pairs"],(1,12)),flush=True)
        else:
            prepare(study)
