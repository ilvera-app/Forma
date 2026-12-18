"""Pin full local source trees, including all scoring and readout files. No in-place downgrades."""
from __future__ import annotations

from collections import Counter
import importlib.metadata
import json
from pathlib import Path
import tempfile
import subprocess
import sys
import os

from forma.paths import HOME,STATE,read,sha,key,require,seal,atomic,component_name

VERSIONS=HOME/"results"/"versions"
INITIAL=HOME/"results"/"first"
FOLDERS=("forma","models","studies","evaluation")


def identifier(s):
    v=component_name(s)
    require(v not in (".",".."),"Invalid release name")
    return v


def members():
    docs=[p for k in FOLDERS for p in sorted((HOME/k).glob("*"))if p.is_file()]
    report=HOME/"results/unfamiliar/README.md"
    if report.is_file():docs.append(report)
    docs.extend(sorted(p for p in (HOME/"models/transfer").glob("*") if p.is_file()))
    docs.extend(sorted(p for p in (HOME/"examples").rglob("*")if p.is_file()and "__pycache__"not in p.parts))
    docs.extend(p for p in (HOME/"PLAN.md",HOME/"BUILD.md",HOME/"README.md",HOME/"RESULTS.md") if p.exists())
    return {f.relative_to(HOME).as_posix():sha(f)for f in docs}


def copy_source(f,src,dest):
    require(not dest.is_symlink()and src.is_file()and sha(src)==f,"Different source")
    if not dest.exists():atomic(dest,src.read_bytes())
    require(sha(dest)==f,"Frozen source changed")


def capture(name):
    folder=VERSIONS/identifier(name)
    current=members()
    for path,h in current.items():copy_source(h,HOME/path,folder/"snapshot"/path)
    receipt=seal(folder/"files.json",dict(files=current,version=name,first=sha(INITIAL/"lock.json"),
             implementation=key(current),release=False,python=sys.version,dependencies={k:importlib.metadata.version(k)
                for k in ("torch","numpy","transformers","safetensors","scipy","scikit-learn","Pillow","tokenizers","z3-solver")}))
    print(name,len(current),receipt,flush=True)


def inventory(name):
    label=identifier(name)
    if label=="first":
        records=read(INITIAL/"lock.json")["files"]
        raw={k.removeprefix("Forma/"):v for k,v in records.items()if k.startswith("Forma/")}
        location=INITIAL/"snapshot"
    elif label in ("integrated","revised-lookup") or (HOME/"results"/label/"revision.json").is_file():
        raw=read(HOME/"results"/label/"revision.json")["files"]
        location=HOME/"results"/label/"changes"
    else:
        location=VERSIONS/label/"snapshot"
        raw=read(VERSIONS/label/"files.json")["files"]
    source={}
    for path,h in raw.items():
        p=Path(path)
        require(not p.is_absolute()and ".."not in p.parts and ":"not in path,"Unsafe capture")
        choices=[location/p,INITIAL/"snapshot"/p,HOME/p]
        current=next((x for x in choices if x.is_file()and sha(x)==h),None)
        require(current,"An archived source is missing or changed: "+path)
        source[path]=current
    return source


def verify(name):
    source=inventory(name)
    external=read(INITIAL/"lock.json")["files"]
    deps={k:h for k,h in external.items()if k.startswith("Forma-research/")}
    for path,h in deps.items():
        require(sha(HOME/"research"/Path(path).relative_to("Forma-research"))==h,
                "Earlier evidence changed")
    print(name,len(source),"internal files ·",len(deps),"prior evidence files",flush=True)


def reproduce(name):
    """Run the actual example with an archived module tree in a disposable local workspace."""
    source=inventory(name)
    # Earlier prospective captures did not include fixtures or every readout's metadata.
    supplemented=[]
    with tempfile.TemporaryDirectory(dir=STATE)as t:
        temp=Path(t)
        for k,p in source.items():copy_source(sha(p),p,temp/k)
        if not (temp/"examples").exists():
            for p in (HOME/"examples/ferry").rglob("*"):
                if p.is_file():
                    k=p.relative_to(HOME)
                    copy_source(sha(p),p,temp/k)
                    supplemented.append(k.as_posix())
        for p in sorted((temp/"models").glob("*.npz")):
            j=p.with_suffix(".json")
            original=HOME/"models"/j.name
            if j.exists()or not original.exists():continue
            if read(original).get("weights")==sha(p):
                copy_source(sha(original),original,j)
                supplemented.append(j.relative_to(temp).as_posix())
        script="""
from pathlib import Path
import sys,os
root=Path(sys.argv[1])
sys.path.insert(0,str(root))
import forma.paths as paths
source=Path(sys.argv[2])
paths.ARCH=source/"research"/"architecture"
paths.WHOLE=paths.ARCH/"whole"
paths.STUDY=paths.WHOLE/"ch4"
paths.INTENT=paths.ARCH/"intent"
paths.HUMAN=paths.INTENT/"independent"
from forma.walkthrough import example
from forma.engine import Engineer
from forma.history import History
with History(paths.STATE/"replay.sqlite")as db:
    response=example(Engineer(),db)
    print(response.brief["decision"]["status"],response.brief["totals"])
    print(response.files.get("proposal.patch",b"").decode())
    print(db.audit()["head"])
"""
        print("Additional current local metadata and fixtures",supplemented,flush=True)
        args=[sys.executable,"-B","-I","-c",script,str(temp),str(HOME)]
        subprocess.run(args,cwd=temp,check=True,timeout=240)


if __name__=="__main__":
    for name in sys.argv[2:]:
        {"capture":capture,"verify":verify,"demo":reproduce}[sys.argv[1]](name)
