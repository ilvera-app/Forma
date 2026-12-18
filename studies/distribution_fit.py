"""Keep complete fit decisions for a comparison of decision context and training loss."""
from __future__ import annotations

from collections import Counter
import math
import sys
import time

import numpy as np
from forma import learn,repair
from forma.mind import Lesson,pack
from forma.paths import read,key,digest,require,sha,seal,save,canonical,HOME,MODELS,atomic
from .induction import FOLDS,SEEDS,learned,inputs,fold,scratch
from .public_data import SOURCE,REPORT
from .transactions import pins,build,positives,files

WORK=SOURCE/"distribution"
R=REPORT/"distribution"


def locations(i):
    return WORK/f"full-{i}.npz",R/f"full-{i}.json"


def prepare(i):
    start=time.monotonic()
    index,stamp=files(i)
    p=read(stamp)
    require(p["pins"]==pins() and p["table"]==sha(scratch(i))and sha(index)==p["corpus"],"Changed fit")
    records=learn.load_lessons(index)
    examples=[]
    experience=learned(i)
    prior=repair.teacher()
    for row in inputs("fit"):
        if i!=fold(row):continue
        source=row["source"]
        try:program,k,marks=build(source,experience)
        except (ValueError,TypeError,SyntaxError,RecursionError,OverflowError,UnicodeError,IndexError):
            continue
        items=program.actions
        pos=positives(source,items,row["after"])
        if not pos or len(items)<=len(pos)or len(pos)>98:continue
        x,estimate=experience.read(program,items,prior,marks)
        targets=np.zeros(len(items),dtype="f")
        targets[pos]=1.
        old=records[len(examples)]
        require(old.group==row["cluster"] and old.y.sum()==len(pos),"Decision changed")
        examples.append(Lesson("repair",old.group,x,targets,old.source))
    require(len(examples)==len(records)==p["count"],"Inconsistent decisions")
    output,meta=locations(i)
    learn.save_lessons(output,examples)
    info=dict(filename=output.name,hash=sha(output),script=sha(__file__),reference=sha(stamp),
              decisions=len(examples),alternatives=sum(v.size for v in examples),fold=i)
    seal(meta,info)
    print(info["fold"],info["decisions"],info["alternatives"],round(time.monotonic()-start,1),flush=True)


def practice(abbreviated=False):
    result=[]
    for i in range(FOLDS):
        source,stamp=files(i)
        output,meta=locations(i)
        info=read(meta)
        require(sha(output)==info["hash"]and sha(__file__)==info["script"]and sha(stamp)==info["reference"]
                and sha(source)==read(stamp)["corpus"],"Changed lessons")
        result.extend(learn.load_lessons(source if abbreviated else output))
    counts=Counter(r.group for r in result)
    for r in result:r.scale=1./math.sqrt(counts[r.group])
    return result


if __name__=="__main__":
    prepare(int(sys.argv[1]))
