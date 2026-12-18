from __future__ import annotations

import json
from pathlib import Path
import platform
import importlib.metadata as packages
import sys
import time
import shutil

from forma.paths import HOME,STATE,MODELS,STUDY,HUMAN,WHOLE,read,sha,key,save,seal,require,component_name
from forma.experience import GROUND,SAMPLES

REPORT=HOME/"results"/"first"
DATA=STATE/"evaluation"/"first"
LOCK=REPORT/"lock.json"
NOTES=HOME/"evaluation"/"PROTOCOL.md"
MODES=["shared","one","literal","random","no_memory","local","separate","no_taste","nonverbal","no_context"]
TARGETS=["Closure","Math","Time"]


def versions():
    return dict(python=sys.version,platform=platform.platform(),packages={
        name:packages.version(name) for name in ("numpy","scipy","torch","tokenizers","Pillow","z3-solver")})


def description():
    files=[*sorted((HOME/"forma").glob("*.py")),HOME/"forma/camera.cjs",HOME/"PLAN.md",
           HOME/"BUILD.md",NOTES,MODELS/"common.npz",MODELS/"common.json",
           MODELS/"concepts.npz",MODELS/"concepts.json",*[MODELS/f"taste-{k}.npz"for k in ("code","visual","writing")],
           *sorted(SAMPLES.glob("*.json")),GROUND/"focus-grades.json",GROUND/"focus-predictions.json",
           *[WHOLE/"diagnosis"/f"observations-{k}.json" for k in TARGETS],
           *[STUDY/f"raw/public-{k}.json"for k in ("ask","acts")],STUDY/"replay-audit.json",
           *[STUDY/f for f in ("machine.py","bindings_live.py","interleave.py","anchor-lock.json")],
           *[HUMAN/f"raw/{k}"for k in ("mbpp.jsonl","learn.json","unmarked.json","sealed.json","runtime/python.wasm")]]
    # Preserve the naming convention of the original evidence ledger.
    def historical_name(file):
        relative = file.relative_to(HOME)
        if relative.parts[0] == "research":
            return (Path("Forma-research") / relative.relative_to("research")).as_posix()
        return (Path("Forma") / relative).as_posix()
    manifest={historical_name(f):sha(f)for f in files}
    return dict(version="first",files=manifest,programs=MODES,diagnosis=TARGETS,
                distribution="retrospective",release=False)


def frozen():
    require(read(LOCK)==description(),"Implementation or evidence changed since freeze")
    return sha(LOCK)


def snapshot():
    contents=description()
    seal(LOCK,contents)
    for name,pin in contents["files"].items():
        if name.startswith("Forma/forma/") or name.startswith("Forma/models/"):
            src=HOME/Path(name).relative_to("Forma")
            dest=REPORT/"snapshot"/Path(name).relative_to("Forma")
            dest.parent.mkdir(parents=True,exist_ok=True)
            if not dest.exists():
                shutil.copyfile(src,dest)
            require(sha(dest)==pin,"Snapshot conflict")
    save(REPORT/"environment.json",versions())
    print(frozen(),len(contents["files"]))


def stamp(name,doc,files):
    root=REPORT
    marker=Path(sys.modules["__main__"].__file__)
    script=sha(marker)
    save(root/(component_name(name)+".json"),
         dict(lock=frozen(),script=script,origin=marker.name,files={k:sha(p)for k,p in files.items()},data=doc))


if __name__=="__main__":
    snapshot()
