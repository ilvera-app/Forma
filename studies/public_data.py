"""Read two public research distributions as inert, version-pinned archives."""
from __future__ import annotations

import io
from pathlib import Path
import sys
import urllib.request
from zipfile import ZipFile

from forma.paths import STATE,HOME,digest,read,sha,key,require,seal,atomic

SOURCE=STATE/"natural"
REPORT=HOME/"results"/"natural"
PACKS={"contest":("appmlk/ConDefects","43f0834a82c5e3bc4516c079fe7765f63b1a15cd"),
       "student":("githubhuyang/refactory","f05583a56c2e3c50aa8cc0327645283f27df3a68")}
POLICY=Path(__file__).with_name("NATURAL.md")


def prefix(name):
    repo,rev=PACKS[name]
    return repo.split("/")[-1]+"-"+rev+"/"


def obtain(name):
    repo,rev=PACKS[name]
    target=SOURCE/(name+".zip")
    url="https://codeload.github.com/"+repo+"/zip/"+rev
    limit=48*1024**2
    if not target.is_file():
        request=urllib.request.Request(url,headers={"User-Agent":"Forma offline public research"})
        with urllib.request.urlopen(request,timeout=90)as response:
            raw=response.read(limit+1)
        require(len(raw)<=limit,"Unexpected download size")
        with ZipFile(io.BytesIO(raw))as z:
            require(all(x.filename.startswith(prefix(name))and x.file_size<limit for x in z.infolist()),
                    "Unexpected checkout")
        atomic(target,raw)
    with ZipFile(target)as z:
        license=z.read(prefix(name)+"LICENSE")
        atomic(SOURCE/(name+".license.txt"),license)
        names=z.namelist()
    details=dict(archive=sha(target),url=url,unpacked=False,license=digest(license),
                 count=len(names),order=key(names),plan=sha(POLICY))
    print(name,len(names),seal(SOURCE/(name+".json"),details),flush=True)


def corpus(name):
    f=SOURCE/(name+".zip")
    require(sha(f)==read(SOURCE/(name+".json"))["archive"],"Dataset changed")
    z=ZipFile(f)
    if name=="student":
        packed=z.read(prefix(name)+"data.zip")
        z.close()
        z=ZipFile(io.BytesIO(packed))
    require(sum(o.file_size for o in z.infolist())<=300*1024**2,"Large archive")
    return z


if __name__=="__main__":
    for item in sys.argv[1:]:
        obtain(item)
        with corpus(item)as z:
            a=z.namelist()
            print(len(a),[v.removeprefix(prefix(item))for v in a if v.endswith(".py")][:4],
                  [v for v in a if v.endswith(".txt")][:3],flush=True)
