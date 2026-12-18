"""Small inert slices of two public suites. No remotely supplied code runs."""
from __future__ import annotations

import ast
from collections import Counter
import gzip
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
import sys
import time
from urllib.request import urlopen,Request
from urllib.error import HTTPError,URLError

from forma import imagine,concepts
from forma.paths import HOME,STATE,read,sha,key,digest,require,seal

LOCAL=STATE/"unseen"
OUT=HOME/"results"/"unseen"
CONTRACT=Path(__file__).with_name("UNNAMED.md")
RELEASE="58817a445ed5b5a0986ccb60a1f9f48edd1fa988"
SECOND="cfcd8921001b7c09d178b255dbca76a94a60ca0d"
RAW="https://raw.githubusercontent.com/thelmuth/"


def source(edition,name,kind):
    stem=f"{name}/{name}-{kind}.json"
    if edition==1:
        return RAW+"program-synthesis-benchmark-datasets/"+RELEASE+"/datasets/"+stem+".gz"
    return "https://psb2-datasets.s3.amazonaws.com/PSB2/datasets/"+stem


def catalogue():
    with urlopen("https://api.github.com/repos/thelmuth/program-synthesis-benchmark-datasets/git/trees/"+
                 RELEASE+"?recursive=1",timeout=24)as reply:
        files=json.load(reply)["tree"]
    names={f["path"].split("/")[1]for f in files if f["path"].startswith("datasets/")and
                    f["path"].endswith("-edge.json.gz")}
    with urlopen(RAW+"psb2-python/"+SECOND+"/psb2/psb2.py",timeout=24)as reply:
        meta=ast.parse(reply.read(64000).decode("utf-8"))
    choices=next(ast.literal_eval(s.value)for s in meta.body if isinstance(s,ast.Assign)and
                 isinstance(s.targets[0],ast.Name)and s.targets[0].id=="PROBLEMS")
    require(len(names)==29 and len(set(choices))==25,"Different suite population")
    for edition,group in ((1,names),(2,choices)):
        for name in sorted(group):
            require(bool(re.fullmatch(r"[a-zA-Z0-9._-]+",name))and name not in (".",".."),"Not a task label")
            yield dict(edition=edition,name=name,id=key(["unknown",edition,name]))


def get(url,n):
    for i in range(3):
        try:
            with urlopen(Request(url,headers={"User-Agent":"Forma local evaluation/1.0"}),timeout=30)as reply:
                handle=gzip.GzipFile(fileobj=reply)if url.endswith(".gz")else reply
                rows=[]
                size=0
                sample=bytearray()
                while len(rows)<n and size<4000000:
                    line=handle.readline(65537)
                    if not line:break
                    if not line.strip():continue
                    size+=len(line)
                    require(len(line)<65537,"Oversize record")
                    sample.extend(line)
                    try:row=json.loads(line)
                    except (ValueError,TypeError,UnicodeError):row=None
                    rows.append(row)
                return dict(rows=rows,sha=digest(bytes(sample)),length=size,etag=reply.headers.get("ETag"))
        except (HTTPError,URLError,TimeoutError,OSError)as err:
            if isinstance(err,HTTPError)and err.code in (403,404):return dict(error=str(err))
            if i>=2:return dict(error=type(err).__name__+" "+str(err)[:110])
            time.sleep(2**i)


def download():
    items=list(catalogue())
    def observe(item):
        record={}
        for kind,n in [("edge",256),("random",1024)]:
            link=source(item["edition"],item["name"],kind)
            path=LOCAL/"inert"/item["id"]/(kind+".json")
            if not path.is_file():
                report=get(link,n)
                if "error"in report:
                    record[kind]=report
                    continue
                seal(path,dict(url=link,**report))
            metadata=read(path)
            require(metadata["url"]==link,"Different source")
            record[kind]=dict(n=len(metadata["rows"]),reference=sha(path))
        return {**item,"sources":record}
    done=[]
    with ThreadPoolExecutor(max_workers=3)as workers:
        for i,r in enumerate(workers.map(observe,items),1):
            done.append(r)
            if i%10==0:print("read",i,flush=True)
    missing=Counter(v["error"]for r in done for v in r["sources"].values()if "error"in v)
    print("unavailable",missing,flush=True)
    if not missing:
        print(seal(OUT/"data.json",dict(suite=done,source=sha(__file__),contract=sha(CONTRACT))),flush=True)

def example(t):
    if type(t)is not dict:return
    fields=sorted((int(f[5:]),x)for f,x in t.items()if re.fullmatch(r"input[0-9]+",f))
    replies=[x for f,x in t.items()if re.fullmatch(r"output[0-9]+",f)]
    if not fields or len(fields)>12 or len(replies)!=1:return
    try:
        row=[concepts.value(x) for j,x in fields]
        answer=concepts.value(replies[0])
    except (ValueError,TypeError):return
    return row,answer


def split(item):
    seen={}
    groups={}
    bad=Counter()
    for k in ("edge","random"):
        data=item["sources"][k]
        if "error"in data:return None,None,dict(reason="Unavailable data")
        name=LOCAL/"inert"/item["id"]/(k+".json")
        require(data["reference"]==sha(name),"Different input")
        group=set()
        for row in read(name)["rows"]:
            q=example(row)
            if q is None:
                bad["shape"]+=1
                continue
            arguments,answer=q
            token=key(arguments)
            if token in seen:
                if not concepts.same(seen[token][1],answer):return None,None,dict(reason="Conflicting outputs")
                bad["repeat"]+=1
            else:seen[token]=q
            group.add(token)
        groups[k]=group
    selected=sorted(groups["edge"])[:8]
    more=sorted(groups["random"]-set(selected))
    cut=24-len(selected)
    selected.extend(more[:cut])
    hidden=more[cut:cut+128]
    require(not set(selected)&set(hidden),"Repeated observation")
    details=dict(unique=len(seen),skipped=dict(bad),given=len(selected),hidden=len(hidden))
    if len(selected)<12 or len(hidden)<32:
        return None,None,dict(**details,reason="Insufficient distinct compatible inputs")
    offered=[seen[t]for t in selected]
    later=[seen[t]for t in hidden]
    try:
        state=imagine.Situation(offered)
        require(all(len(x)==state.input_n for x,y in later),"Unexpected arity")
    except (ValueError,TypeError):
        return None,None,dict(**details,reason="Unstable interface")
    return offered,later,dict(**details,reason=None)


def setup():
    root=read(OUT/"data.json")
    require(root["contract"]==sha(CONTRACT),"Contract changed")
    incidents=[]
    for raw in root["suite"]:
        given,reserved,why=split(raw)
        j=raw["id"]
        incident=dict(group=raw["edition"],id=j,division=why)
        if given:
            incident.update(trial=seal(LOCAL/"questions"/(j+".json"),given),
                           grade=seal(LOCAL/"withheld"/(j+".json"),reserved))
        incidents.append(incident)
    print(Counter((item["group"],item["division"]["reason"])for item in incidents))
    print(seal(OUT/"sample.json",dict(data=sha(OUT/"data.json"),code=sha(__file__),contract=sha(CONTRACT),
           items=sorted(incidents,key=lambda r:r["id"])),),flush=True)


if __name__=="__main__":
    if sys.argv[1]=="download":download()
    if sys.argv[1]=="setup":setup()
