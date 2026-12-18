"""Frozen artifact perception. No answers, identities or popularity scores in the measurements."""
from __future__ import annotations

import sys
import time
from pathlib import Path
import zipfile
import numpy as np
from forma.perception import writing_signals,code_signals,matrix
from forma.mind import pack
from forma.paths import STUDY,MODELS,STATE,read,sha,key,save,require
from forma.taste_data import source

DIR=STATE/"appearance"


def training_examples(domain):
    source()
    if domain=="visual":
        from repeated import setup
        _,_,_,deep,thumb,_,_,_=setup()
        return [v.astype("f")for v in [*deep.transpose(1,0,2),thumb]]
    if domain=="code":
        from code_people import ZIP
        items=[]
        with zipfile.ZipFile(ZIP)as z:
            for label in ("java","cuda","python"):
                names=sorted([f for f in z.namelist()if f.startswith(f"dataset/snippets/{label}/")and f.endswith(".jsnp")],
                             key=lambda s:int(Path(s).stem))
                items.extend([z.read(k).decode("utf8","replace")for k in names])
        return matrix([code_signals(text) for text in items])
    if domain=="writing":
        from prose_sensor import material
        data=material()
        examples=[]
        start=time.monotonic()
        for i,row in enumerate(data):
            for name in ("text1","text2"):
                examples.append(writing_signals(row[name]))
            if (i+1)%200==0:
                print(domain,i+1,round(time.monotonic()-start,1),flush=True)
        return matrix(examples)
    raise ValueError(domain)


def populate(domain):
    arrays=training_examples(domain)
    f=DIR/f"{domain}.npz"
    pack(f,**{f"x{i}":a for i,a in enumerate(arrays)})
    desc=dict(features=sha(f),domain=domain,dimensions=[list(a.shape)for a in arrays],
              measurement=sha(__file__))
    save(f.with_suffix(".json"),desc)
    print(domain,desc["dimensions"],flush=True)


def get(domain):
    path=DIR/f"{domain}.npz"
    require(sha(path)==read(path.with_suffix(".json"))["features"],"Different observations")
    with np.load(path,allow_pickle=False)as data:
        return [data[f"x{i}"]for i in range(len(data.files))]


if __name__=="__main__":
    for domain in sys.argv[1:]:
        populate(domain)
