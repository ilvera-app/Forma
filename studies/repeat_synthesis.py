"""Reuse the frozen public questions and grading protocols, with a separate run directory.

This is a diagnostic on previously exposed tasks. Neither benchmark is fresh.
Adapters only change routing, provenance and output paths. The original source
trees, question hashes, graders and budgets remain available for comparison.
"""
from __future__ import annotations

import sys
from pathlib import Path
from dataclasses import replace

from forma.engine import Engineer,Settings
from forma.paths import read,key,sha,seal,require,HOME,STATE,component_name
from . import track_run,unknown_test

OUT=HOME/"results/combinations"
STORAGE=STATE/"combinations"


def copy(file,destination):
    if not destination.exists():
        destination.parent.mkdir(exist_ok=True,parents=True)
        with destination.open("xb")as f:f.write(file.read_bytes())
    require(sha(destination)==sha(file),"Wrong exposure")


class Alternate(Engineer):
    def work(self,history,project,brief,settings=Settings(),**opts):
        # The partner uses automatic mode on a second attempt. Only the single
        # first-call policy explicitly pays for the learned fragment route.
        return super().work(history,project,brief,replace(settings,patterns="effects"),**opts)

    def pursue(self,history,project,brief,settings=Settings(),**opts):
        normal=Engineer(self.mind,self.library,self.panel)
        return normal.pursue(history,project,brief,settings,**opts)


def with_effects(**options):
    selected=options.pop("decompose")
    return Settings(**options,patterns=selected)


def prepare(task,stage,label):
    learn=task=="anonymous"
    m=unknown_test if learn else track_run
    sources=m.OUT
    dest=OUT/label/task
    raw=m.LOCAL if learn else m.ROOT
    location=STORAGE/label/task
    record=m.roster()
    for f in (["sample.json","data.json"]if learn else ["population.json","data.json"]):
        copy(sources/f,dest/f)
    for r in record:
        name=r["id"]+".json"
        copy(raw/"questions"/name,location/"questions"/name)
        if stage=="grade":
            path="withheld"if learn else "later"
            copy(raw/path/name,location/path/name)
    m.OUT=dest
    def changes(base):
        return dict(base,diagnostic=True,adapter=sha(__file__),previous=sha(sources/"result.json"),label=label)
    if learn:
        original=m.metadata
        m.metadata=lambda:changes(original())
        m.METHODS=("effects","types")
        m.Settings=with_effects
        m.LOCAL=location
    else:
        original=m.lock
        m.lock=lambda:changes(original())
        m.Engineer=Alternate
        m.ROOT=location
    return m


if __name__=="__main__":
    task,stage,label=sys.argv[1:4]
    require(task in ("anonymous","practice"),"Unregistered comparison")
    study=prepare(task,stage,component_name(label))
    if stage=="setup":
        if study is unknown_test:study.begin()
        else:print(seal(study.OUT/"setting.json",study.lock()))
    elif stage=="predict":study.predict(int(sys.argv[4]))
    elif stage=="commit":print(study.commit())
    elif stage=="grade":study.grade(int(sys.argv[4]))
    elif stage=="report":study.report()
