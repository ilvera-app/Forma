"""Read numeric design ratings and pixel sources. Never pass the annotation text to a model."""
from __future__ import annotations

from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha1
import csv
import json
from pathlib import Path
import sys
import time
from urllib.request import urlopen,Request
from urllib.error import HTTPError,URLError

from forma.paths import HOME,STATE,MODELS,read,key,digest,require,sha,seal,atomic

LOCAL=STATE/"craft"
OUT=HOME/"results"/"craft"
STUDY=Path(__file__).with_name("CRAFT.md")
VOXEL="a675f84fbb93e23e1a74681638951c8efe18c0eb"
RATER="adc92136cdaecf6a5c8bb85af08594dd9271eb00"
BLAME="a7abf4ff0cb9f3879c01d89b90d2473caba44117"
BASE="https://huggingface.co/"
RICO="https://storage.googleapis.com/crowdstf-rico-uiuc-4540/rico_dataset_v0.1/"
RATINGS=f"https://raw.githubusercontent.com/google-research-datasets/uicrit/{RATER}/uicrit_public.csv"
COLUMNS=("design_quality_rating","aesthetics_rating","usability_rating","learnability","efficency")


def fetch(url,cap):
    for i in range(4):
        try:
            with urlopen(Request(url,headers={"User-Agent":"Forma local academic screen evaluation/1.0"}),timeout=30)as r:
                body=r.read(cap+1)
                require(len(body)<=cap and r.status==200,"Invalid response")
                return body
        except HTTPError as e:
            if e.code not in (429,500,502,503,504)or i==3:raise
            time.sleep(max(int(e.headers.get("Retry-After","0")),5*(2**i)))
        except (URLError,TimeoutError,ConnectionError):
            if i>=3:raise
            time.sleep(2**i)


def table(name,url,h=None):
    f=LOCAL/name
    if not f.is_file():
        blob=fetch(url,6000000)
        if h:
            require(sha1(f"blob {len(blob)}\0".encode()+blob).hexdigest()==h,"Unrecognized rating table")
        atomic(f,blob)
    if h:
        require(sha1(f"blob {f.stat().st_size}\0".encode()+f.read_bytes()).hexdigest()==h,"Changed ratings")
    return f


def import_index():
    f=table("reviews.csv",RATINGS,BLAME)
    g=table("apps.csv",RICO+"ui_details.csv")
    with f.open(encoding="utf-8-sig",newline="")as handle:
        ids=Counter(int(t["rico_id"])for t in csv.DictReader(handle))
    with g.open(encoding="utf-8-sig",newline="")as handle:
        apps={int(t["UI Number"]):t["App Package Name"]for t in csv.DictReader(handle)if int(t["UI Number"])in ids}
    print(len(ids),len(apps),Counter(ids.values()),flush=True)
    require(set(ids)==set(apps),"Missing app")
    def index(j):
        addr=f"api/datasets/Voxel51/rico/tree/{VOXEL}/data/data_{j}"
        p=LOCAL/"index"/f"{j}.json"
        if not p.exists():
            rows=json.loads(fetch(BASE+addr,900000))
            filtered=[]
            for row in rows:
                file=row["path"]
                i=int(Path(file).stem)
                if i not in ids:continue
                require(file==f"data/data_{j}/{i}.jpg"and row["type"]=="file","Unexpected file")
                filtered.append(dict(id=i,path=file,length=row["size"],digest=row["lfs"]["oid"]))
            seal(p,dict(folder=j,size=len(rows),records=filtered))
        return read(p)
    found={}
    with ThreadPoolExecutor(max_workers=3)as workers:
        for j,record in enumerate(workers.map(index,range(67))):
            for item in record["records"]:
                i=item["id"]
                require(i not in found,"Ambiguous screen id")
                found[i]=item
            if j%10==0:print(j,len(found),flush=True)
    roster=[dict(id=i,app=apps[i],file=found.get(i),n=ids[i])for i in sorted(ids)]
    print(len(roster),len(found),int(sum(x["length"]for x in found.values())/1e6),flush=True)
    print(seal(OUT/"source.json",dict(images=VOXEL,source=RATER,contract=sha(STUDY),ratings=sha(f),apps=sha(g),
            identifiers=seal(LOCAL/"roster.json",roster),missing=len(roster)-len(found),sample=len(roster))))


def file(i):return LOCAL/"pixels"/f"{int(i)}.jpg"


def roster():
    source=read(OUT/"source.json")
    require(source["identifiers"]==sha(LOCAL/"roster.json")and source["ratings"]==sha(LOCAL/"reviews.csv")
            and source["apps"]==sha(LOCAL/"apps.csv")and source["contract"]==sha(STUDY),"Input changed")
    return read(LOCAL/"roster.json")


def obtain():
    def fetch_one(entry):
        info=entry["file"]
        if not info:return False
        path=file(entry["id"])
        if not path.is_file():
            try:
                raw=fetch(BASE+"datasets/Voxel51/rico/resolve/"+VOXEL+"/"+info["path"],2000000)
            except HTTPError as e:
                if e.code==404:return False
                raise
            require(len(raw)==info["length"] and raw.startswith(b"\xff\xd8\xff") and
                    digest(raw)==info["digest"],"Different screenshot")
            atomic(path,raw)
        require(sha(path)==info["digest"],"Local screenshot mismatch")
        return True
    started=time.monotonic()
    with ThreadPoolExecutor(max_workers=3)as workers:
        available=0
        for j,ok in enumerate(workers.map(fetch_one,roster()),1):
            available+=int(ok)
            if j%50==0:print(j,available,round(time.monotonic()-started,1),flush=True)
    print("available",available,flush=True)

def group():
    raw=roster()
    joined=defaultdict(set)
    clusters={}
    for t in raw:
        if not t["file"]:continue
        joined[t["file"]["digest"]].add(t["app"])
        clusters[t["app"]]={t["app"]}
    for apps in joined.values():
        members=set().union(*(clusters[v]for v in apps))
        for a in members:clusters[a]=members
    sets={"fit":[],"development":[],"held":[]}
    absent=Counter()
    for t in raw:
        if not t["file"]:
            absent["outside mirror"]+=1
            continue
        if not file(t["id"]).is_file():
            absent["missing file"]+=1
            continue
        require(sha(file(t["id"]))==t["file"]["digest"],"Wrong pixels")
        family=sorted(clusters[t["app"]])
        bucket=int(key(["craft-1",family])[:8],16)%10
        split="held"if bucket<2 else "development"if bucket<4 else "fit"
        sets[split].append(dict(id=t["id"],cluster=key(family),app=key(t["app"]),image=t["file"]["digest"]))
    scores={}
    for split,records in sets.items():
        scores[split]=dict(n=len(records),groups=len({t["cluster"]for t in records}),
                   apps=len({t["app"]for t in records}),images=len({t["image"]for t in records}),
                   source=seal(LOCAL/(split+".json"),records))
    print(scores,absent,flush=True)
    print(seal(OUT/"input.json",dict(sets=scores,excluded=absent,code=sha(__file__),source=sha(OUT/"source.json"))))


def ids(split):
    group=read(OUT/"input.json")
    path=LOCAL/(split+".json")
    require(sha(path)==group["sets"][split]["source"]and sha(OUT/"source.json")==group["source"],
            "Modified groups")
    return read(path)


def grades(split,commit=None):
    if split=="held":
        require(commit and sha(OUT/"committed.json")==commit,"Commit an answer before grading")
    rows=ids(split)
    requested={x["id"]for x in rows}
    ratings=defaultdict(list)
    roster()
    with (LOCAL/"reviews.csv").open(encoding="utf-8-sig",newline="")as handle:
        for item in csv.DictReader(handle):
            i=int(item["rico_id"])
            if i in requested:
                grades=[float(item[field])if item[field].strip()else None for field in COLUMNS]
                require(all(grade is None or 1<=grade<=limit for grade,limit in zip(grades,[10,10,10,5,5],strict=True)),
                             "Corrupt numeric judgment")
                ratings[i].append(grades)
    require(set(ratings)==requested,"Missing rater record")
    return [ratings[t["id"]]for t in rows]


if __name__=="__main__":
    if sys.argv[1]=="index":import_index()
    if sys.argv[1]=="download":obtain()
    if sys.argv[1]=="split":group()
