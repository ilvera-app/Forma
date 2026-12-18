"""Bind only broken implementations to previously recorded measurements."""
from __future__ import annotations

from collections import Counter
import sys
import urllib.request
import ast
from pathlib import Path
from .interface_data import POOL
from forma.paths import STATE,HOME,HUMAN,STUDY,read,sha,key,save,seal,require,digest,atomic,canonical

BASE=STATE/"fix"
REPORT=HOME/"results"/"fix"
PROTOCOL=Path(__file__).with_name("FIX.md")
VERSION="9a41762f73a8cb23bb5811b73d5aab164efcf378"
URL=f"https://huggingface.co/datasets/bigcode/humanevalpack/resolve/{VERSION}/python/test-00000-of-00001.parquet"
ARCHIVE=BASE/"judge"/"pack.parquet"
EXPECTED="ed5f15d789156e21222bfcd556c425a39042355c84ae1e8b058abd6a3d7f8075"


def scan(columns):
    sys.path[0:0]=[str(HUMAN/"vendor"),str(STUDY/"vendor")]
    import duckdb
    import warnings
    table=duckdb.read_parquet(str(ARCHIVE)).select(*columns)
    return [dict(zip(columns,t,strict=True))for t in table.fetchall()]


def secure():
    if not ARCHIVE.exists():
        req=urllib.request.Request(URL,headers={"User-Agent":"Local engineering research"})
        with urllib.request.urlopen(req,timeout=30)as r:response=r.read(8*1024**2)
        require(len(response)<8*1024**2 and response.startswith(b"PAR1")and response.endswith(b"PAR1"),
                "Unexpected release format")
        atomic(ARCHIVE,response)
    print(sha(ARCHIVE),ARCHIVE.stat().st_size)
    data=scan(["task_id","entry_point","declaration","buggy_solution"])
    print("available",len(data),data[0]["task_id"])
    valid=Counter()
    for r in data:
        try:
            t=ast.parse(r["declaration"]+r["buggy_solution"])
            valid["parsed"]+=1
            valid["aligned"]+=int(any(isinstance(n,ast.FunctionDef)and n.name==r["entry_point"]for n in t.body))
        except SyntaxError:
            valid["outside"]+=1
    print(valid)


def acquire():
    if not ARCHIVE.exists():secure()
    require(sha(ARCHIVE)==EXPECTED,"Changed task source")
    previous=read(POOL/"manifest.json")
    require(sha(POOL/"public.json")==previous["files"]["public"]and
         sha(POOL/"observed.json")==previous["files"]["observations"],"Different measurement set")
    corpus=scan(["task_id","entry_point","declaration","buggy_solution"])
    interface={v["identity"]:v for v in read(POOL/"public.json")}
    tasks=[]
    absent=[]
    for r in corpus:
        identity="HumanEval/"+r["task_id"].split("/")[-1]
        current=interface.get(identity)
        if not current:
            absent.append(dict(id=identity,reason="no compatible outcomes"))
            continue
        if r["entry_point"]!=current["name"]:
            absent.append(dict(id=identity,reason="different function"))
            continue
        source=r["declaration"]+r["buggy_solution"]
        tasks.append(dict(id=identity,index=int(identity.split("/")[-1]),source=source,
            entry=current["name"],exposed=current["inputs"],queries=current["available"],
            revision=digest(source.encode()),receipt=current["source"]))
    require(len({t["id"]for t in tasks}|{t["id"]for t in absent})==164,"Lost task")
    pin=seal(BASE/"visible.json",tasks)
    seal(REPORT/"inventory.json",dict(version=VERSION,archive=EXPECTED,source=URL,inputs=pin,
          task_count=len(corpus),outside=absent,available=len(tasks),measurement=sha(POOL/"manifest.json"),
          agreement=sha(PROTOCOL),script=sha(__file__)))
    print("mapped",len(tasks),Counter(t["reason"]for t in absent))


if __name__=="__main__":
    acquire()
