"""Take the predetermined first seed. Remap remembered effects into the new coordinates."""
from __future__ import annotations

import numpy as np
from .shared import ROOT,SEEDS,REPORT,label
from forma.paths import read,save,sha,key,require,atomic,MODELS,HOME
from forma.joint import Joint
from forma.mind import pack
from forma.experience import tasks
from forma.imagine import Situation
from forma.transfer import Library,exposure,axes,operation
from forma.concepts import Term


def index(brain,lex,inputs):
    features=np.stack([exposure(Situation(inputs[r["ancestry"]]),brain)for r in lex.records])
    ops=np.stack([operation(Term.read(r["relation"]))for r in lex.records])
    return dict(**axes(features,ops),measurements=features,words=lex.data["words"])


def inputs():
    return {"mbpp/fit/"+str(t["id"]):t["rows"]for t in tasks()if t["split"]=="fit"and t["eligible"]}


def bundle():
    name=label("shared",SEEDS[0])
    path=ROOT/f"{name}.npz"
    summary=read(REPORT/f"{name}.json")
    require(sha(path)==summary["model"],"Changed model")
    dest=MODELS/"whole.npz"
    atomic(dest,path.read_bytes())
    brain=Joint(dest)
    original=Library()
    lexicon=index(brain,original,inputs())
    path=MODELS/"whole-concepts.npz"
    pack(path,**lexicon)
    new=dict(original.meta,model=brain.identity,weights=sha(path),directions=lexicon["axes"].shape[1])
    save(path.with_suffix(".json"),new)
    save(dest.with_suffix(".json"),dict(**summary,selection="First predeclared seed for research replay",
          learned_concepts=sha(path),replaces_release=False))
    loaded=Library(name="whole-concepts")
    print(brain.identity,loaded.meta["directions"])


if __name__=="__main__":
    bundle()
