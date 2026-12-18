"""Learn edit forms from fit cases only. Each training target remains outside its pattern table."""
from __future__ import annotations

from collections import Counter
import sys,time

from forma import schema,natural
from forma.paths import read,key,digest,require,sha,seal,save,canonical,HOME,MODELS
from .public_data import SOURCE,REPORT

FOLDS=4
SEEDS=(3409,2711,6241)


def fold(row):
    return int(row["cluster"][:8],16)%FOLDS


def inputs(name):
    meta=read(REPORT/"inventory.json")
    path=SOURCE/(name+".json")
    require(sha(path)==meta["partitions"][name]["public"],"Changed split")
    return [v for v in read(path) if v["state"]=="ready"]


def scratch(index):
    root=SOURCE/"natural"
    return root/("grammar-"+str(index)+".json")if index>=0 else MODELS/"grammar.json"


def mine(index):
    before=time.monotonic()
    rows=[v for v in inputs("fit")if fold(v)!=index]
    data=natural.teach([(r["cluster"],r["source"],r["after"])for r in rows])
    out=scratch(index)
    tag=seal(out,data)
    result=dict(pairs=len(rows),groups=len({v["cluster"]for v in rows}),fold=index,scheduled=sha(SOURCE/"sets.json"),
            engine=sha(natural.__file__),adapter=sha(schema.__file__),script=sha(__file__),
            forms=len(data["rulebook"]),transitions=len(data["frequency"]),context=len(data["environment"]),
            symbols=data["symbols"],usable=data["pairs"],pin=tag)
    print(result,round(time.monotonic()-before,3),flush=True)
    seal(REPORT/("grammar-"+str(index)+".json"),result)


def learned(index):
    file=scratch(index)
    report=read(REPORT/("grammar-"+str(index)+".json"))
    require(sha(file)==report["pin"] and sha(schema.__file__)==report["adapter"],"Unbound grammar")
    return natural.Experience(read(file))


if __name__=="__main__":
    for raw in sys.argv[1:]:mine(int(raw))
