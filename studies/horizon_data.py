"""Separate repositories and exact bodies. The delivered training file contains no test examples."""
import re,sys,ast,random,warnings,os
from collections import Counter
import numpy as np
from forma.paths import *
from forma.horizon_sense import (surface,encode_code,site_features,clean_source,body_key,operation,holes,
                                 INDEX,LABELS,CONTEXT_WIDTH,TEXT_WIDTH,CODE_WIDTH,pad)
from .horizon_sources import ROOT,OUT,GROUPS
from .horizon_corpus import CORPUS,FILES
from .horizon_projects import EXTRAS

DATA=ROOT/"datasets"
sys.path.insert(0,str(HUMAN/"vendor"))
import pyarrow.parquet as pq

def normalize(s):return re.sub("[^a-z0-9]","",s.lower())


def records(split,index=0,parts=1):
    p=CORPUS/(split+".parquet")
    require(sha(p)==FILES[split][0],"Unexpected source")
    data=pq.ParquetFile(p)
    for batch in data.iter_batches(1000,row_groups=list(range(index,data.num_row_groups,parts)),
                  columns=["repository_name","func_path_in_repository","func_name","func_code_string",
                           "func_documentation_string"],use_threads=False):
        for row in batch.to_pylist():yield row


def external():
    packages=set(sum(GROUPS.values(),[])+sum(EXTRAS.values(),[]))
    packages.update("astropy django matplotlib requests flask seaborn xarray pytest scikit-learn sphinx sympy pylint".split())
    return set(map(normalize,packages))


def prior_bodies():
    result=set()
    for group in ("links","projects"):
        for t in read(ROOT/group/"completion.json")["tasks"]:
            f=clean_source(t["raw"])
            if f:result.add(body_key(f))
    return result


def pack(split,j=0,n=1):
    warnings.simplefilter("ignore")
    stats=Counter()
    forbidden=external()
    prior=prior_bodies()
    repos=set()
    if split!="test":
        for tag in (("test","validation") if split=="train" else ("test",)):
            p=read(DATA/(tag+".manifest"))
            prior.update(p["bodies"])
            repos.update(p["repos"])
    words=[]
    codes=[]
    sites=[]
    label=[]
    owner=[]
    info=[]
    local=set()
    accepted=set()
    actual=[]
    for r in records(split,j,n):
        stats["raw"]+=1
        repo=r["repository_name"].lower()
        if repo in repos or normalize(repo.split("/")[-1]) in forbidden:
            stats["repository"]+=1
            continue
        raw=r["func_code_string"]
        doc=r["func_documentation_string"]
        if not doc or not raw or len(raw)>6000 or len(doc)>6000:
            stats["size"]+=1
            continue
        try:
            f=clean_source(raw)
            if not f:raise ValueError()
            sig=body_key(f)
            if sig in prior or sig in local:
                stats["duplicate"]+=1
                continue
            text=surface(doc)
            body=ast.unparse(ast.Module(body=f.body,type_ignores=[]))
            code=encode_code(r["func_name"],body)
            if len(text)<4 or len(code)<5:
                stats["short"]+=1
                continue
            opts=[]
            if len(body)<2600:
                for node,k in holes(f):
                    op=operation(node,k)
                    if (k,op)in INDEX:opts.append((node,k,op))
            shuffled=random.Random(int(sig[:12],16))
            shuffled.shuffle(opts)
            features=[(site_features(f,node,k),INDEX[k,op]) for node,k,op in opts[:2]]
        except (ValueError,TypeError,SyntaxError,KeyError,AttributeError,OverflowError,RecursionError,UnicodeError):
            stats["parse"]+=1
            continue
        local.add(sig)
        accepted.add(repo)
        for vec,y in features:
            sites.append(vec);label.append(y);owner.append(len(words))
        words.append(text);codes.append(code)
        actual.append(sig)
        if split!="train":
            info.append(dict(repo=repo,path=r["func_path_in_repository"],name=r["func_name"],sig=sig))
    require(len(words) and len(sites),"No supported examples")
    stem=split if n==1 else split+str(j)
    DATA.mkdir(parents=True,exist_ok=True)
    file=DATA/(stem+".npz")
    with file.open("xb")as f:
        np.savez(f,text=pad(words,TEXT_WIDTH).astype("uint16"),code=pad(codes,CODE_WIDTH).astype("uint16"),
           site=pad(sites,CONTEXT_WIDTH).astype("uint16"),label=np.array(label,dtype="int16"),owner=np.array(owner,dtype="int32"))
    receipt=dict(stats=stats,examples=len(words),operations=len(sites),repos=sorted(accepted),bodies=actual,file=sha(file))
    seal(DATA/(stem+".manifest"),receipt)
    if info:seal(DATA/(stem+".meta"),info)
    print(stem,stats,len(words),len(sites),len(accepted),flush=True)


def combine():
    parts=[read(DATA/f"train{i}.manifest")for i in range(4)]
    excluded=set()
    repos=set()
    for tag in ("validation","test"):
        p=read(DATA/(tag+".manifest"))
        require(not excluded.intersection(p["bodies"]) and not repos.intersection(p["repos"]),"Invalid partition")
        excluded.update(p["bodies"]);repos.update(p["repos"])
    train_repos=set()
    values={}
    ids=[]
    taken=set()
    for i,meta in enumerate(parts):
        idx=[j for j,sig in enumerate(meta["bodies"])if sig not in taken]
        ids.extend(meta["bodies"][j] for j in idx)
        taken.update(meta["bodies"])
        train_repos.update(meta["repos"])
        p=DATA/f"train{i}.npz"
        require(sha(p)==meta["file"],"Changed partition")
        with np.load(p,allow_pickle=False)as data:
            mapping=np.full(len(data["text"]),-1,dtype="int32")
            mapping[idx]=np.arange(len(ids)-len(idx),len(ids))
            targets=mapping[data["owner"]]
            keep=targets>=0
            for k in ("text","code","site","label","owner"):
                a=data[k][idx]if k in ("text","code")else targets[keep]if k=="owner"else data[k][keep]
                values.setdefault(k,[]).append(a)
    require(not taken.intersection(excluded)and not train_repos.intersection(repos),"Train/test overlap")
    output=DATA/"train.npz"
    with output.open("xb")as f:np.savez(f,**{k:np.concatenate(v) for k,v in values.items()})
    receipt=dict(examples=len(ids),operations=sum(len(v)for v in values["label"]),file=sha(output),
            repos=sorted(train_repos),bodies=ids)
    seal(DATA/"train.manifest",receipt)
    results={}
    for tag in ("train","validation","test"):
        p=read(DATA/(tag+".manifest"))
        results[tag]=dict(examples=p["examples"],sites=p["operations"],files=p["file"],repos=len(p["repos"]))
    seal(OUT/"data.json",dict(corpus=results,source=sha(__file__),vocabulary=key(LABELS),
         intersection=dict(repositories=0,exact_bodies=0),raw={k:v[0]for k,v in FILES.items()}))
    print(results)


if __name__=="__main__":
    cmd=sys.argv[1]
    if cmd=="merge":combine()
    elif cmd in ("test","validation"):pack(cmd)
    else:pack("train",int(cmd),4)
