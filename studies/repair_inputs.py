"""Separate acquisition from prediction and judgment. No checkout or host execution."""
from __future__ import annotations

from collections import Counter
import json
from pathlib import Path
import urllib.request
import zipfile
import sys
import re

from forma.paths import STATE,HOME,require,digest,key,seal,sha,read,atomic

SOURCE="https://codeload.github.com/jkoppel/QuixBugs/zip/"
VERSION="4257f44b0ff1181dedaedee6a447e133219fcebf"
PROTOCOL=Path(__file__).with_name("REPAIR.md")
ROOT=STATE/"repairs"
REPORT=HOME/"results"/"repairs"
RELEASE=ROOT/(VERSION+".zip")
PREFIX="QuixBugs-"+VERSION+"/"
ARCHIVE="0926648bc8bb4a027428785c5fbb8e36acae4555e4beec181934859d53298c62"


def obtain():
    if not RELEASE.exists():
        r=urllib.request.Request(SOURCE+VERSION,headers={"User-Agent":"Forma local evaluation"})
        with urllib.request.urlopen(r,timeout=60)as response:
            raw=response.read(12*1024**2)
        require(len(raw)<12*1024**2,"Oversize release")
        atomic(RELEASE,raw)
    with zipfile.ZipFile(RELEASE)as z:
        require(all(f.filename.startswith(PREFIX) for f in z.infolist()),"Wrong release")
        files=[f.filename[len(PREFIX):]for f in z.infolist()]
        print("Release",sha(RELEASE),len(files),Counter(p.split("/")[0]for p in files))
        print("Interface distribution",Counter(p.split(".")[-1] for p in files if p.startswith("json_testcases/")))
        print("Files in buggy directory",Counter(p.split(".")[-1]for p in files if p.startswith("python_programs/")))


def content(z,path):
    name=PREFIX+path
    require(z.getinfo(name).file_size<2*1024**2,"Unexpected individual source size")
    return z.read(name)


def acquire():
    if not RELEASE.exists():obtain()
    require(sha(RELEASE)==ARCHIVE,"Wrong source version")
    public=[]
    later=[]
    census=[]
    with zipfile.ZipFile(RELEASE)as z:
        files=[f.filename[len(PREFIX):]for f in z.infolist()]
        names=sorted(Path(f).stem for f in files if f.startswith("python_programs/")and f.endswith(".py")
                   and not f.endswith("_test.py")and Path(f).stem!="node")
        require(len(names)==40,"Interface inventory changed")
        for i,name in enumerate(names):
            source=f"python_programs/{name}.py"
            tests=f"json_testcases/{name}.json"
            code=content(z,source)
            entry=dict(id=i,target=source,source=digest(code))
            census.append(entry)
            if tests not in files:
                entry.update(missing="object-based tests")
                continue
            data=content(z,tests)
            grouped={}
            for line in data.splitlines():
                args,want=json.loads(line)
                if type(args)is not list:args=[args]
                tag=key(args)
                require(tag not in grouped or key(grouped[tag][1])==key(want),"Conflicting observations")
                grouped[tag]=[args,want]
            rows=list(grouped.values())
            n=min(4,len(rows)//2)
            entry.update(tests=digest(data),count=len(rows),public=n)
            if not n:
                entry.update(missing="insufficient examples")
                continue
            public.append(dict(id=i,path=source,code=code.decode(),name=name,rows=rows[:n]))
            later.append(dict(id=i,rows=rows[n:],path=f"correct_python_programs/{name}.py"))
        license=content(z,"LICENSE")
        atomic(ROOT/"LICENSE",license)
    pin=seal(ROOT/"public.json",public)
    hidden=seal(ROOT/"separate"/"judge.json",later)
    seal(REPORT/"inventory.json",dict(version=VERSION,source=SOURCE+VERSION,release=ARCHIVE,license=digest(license),
                script=sha(__file__),contract=sha(PROTOCOL),inventory=census,visible=pin,separate=hidden))
    print(len(names),len(public),sum(len(t["rows"])for t in public),sum(len(t["rows"])for t in later))


if __name__=="__main__":
    acquire()
