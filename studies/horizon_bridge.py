"""Training-only alignment between executed behavior, code and documentation."""
from studies.horizon_data import *
from collections import defaultdict
from studies import horizon_measure as h
from studies.horizon_issues import admissible
from forma.horizon_features import measure
from forma import lab,concepts

DIR=ROOT/"bridges"


def sample(j):
    warnings.simplefilter("ignore")
    train=read(DATA/"train.manifest")
    keep={sig:i for i,sig in enumerate(train["bodies"])}
    seen=set()
    examples=[]
    for r in records("train",j,4):
        if len(r["func_code_string"])>1500 or not admissible(r["func_documentation_string"]):continue
        if "(self" in r["func_code_string"][:120] or "(cls"in r["func_code_string"][:120]:continue
        try:
            f=clean_source(r["func_code_string"])
            if not f:continue
            sig=body_key(f)
            if sig not in keep or sig in seen:continue
            t=h.source(f)
            if not t:continue
            seen.add(sig)
            examples.append((keep[sig],t))
        except h.SAFE:continue
    print(j,len(examples),flush=True)
    records0=[]
    for i in range(0,len(examples),36):
        subset=examples[i:i+36]
        calls=[(r["raw"],r["name"],h.values(r["id"],r["d"]))for idx,r in subset]
        replies,stats=lab.group(calls,size=12)
        for (idx,t),reply in zip(subset,replies):
            families=defaultdict(list)
            for x,result in zip(reply.calls,reply.results):
                if not result["ran"]:continue
                try:
                    v=concepts.value(result["value"])
                    if len(canonical(v))>500:continue
                    families[tuple(type(z).__name__ for z in x+[v])].append([x,v])
                except h.SAFE:continue
            for rows in families.values():
                if len(rows)<5 or len({key(y) for x,y in rows})<2:continue
                try:
                    for part in (rows[:3],rows[:6],rows[-4:]):
                        vec=measure(part)
                        if np.isfinite(vec).all():records0.append((idx,vec))
                except h.SAFE:continue
    DIR.mkdir(exist_ok=True,parents=True)
    p=DIR/f"part{j}.npz"
    with p.open("xb")as f:np.savez(f,index=np.array([i for i,x in records0]),x=np.stack([x for i,x in records0]))
    seal(DIR/f"part{j}.json",dict(source=sha(__file__),file=sha(p),unique=len(set(i for i,x in records0)),n=len(records0)))
    print("links",j,len(records0))


def grade():
    indices=[]
    values=[]
    for j in range(4):
        p=DIR/f"part{j}.npz"
        m=read(DIR/f"part{j}.json")
        require(m["source"]==sha(__file__)and sha(p)==m["file"],"Changed transfer records")
        with np.load(p,allow_pickle=False)as data:
            indices.extend(data["index"])
            values.extend(data["x"])
    index=np.asarray(indices,dtype=np.int32)
    unique=sorted(set(index))
    p=DIR/"combined.npz"
    with p.open("xb")as f:np.savez(f,index=index,x=np.stack(values))
    seal(OUT/"bridge.json",dict(n=len(index),distinct=len(unique),file=sha(p),source=sha(__file__)))
    print("combined",len(index),len(unique))


if __name__=="__main__":
    if sys.argv[1]=="grade":grade()
    else:sample(int(sys.argv[1]))
