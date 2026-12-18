"""Choose on development only, before any held answers are opened."""
from __future__ import annotations

from pathlib import Path
from .distribution_compare import *
from . import distribution_compare

SCORE=Path(__file__).with_name("CHOICE.md")


def complexity(mode):
    # Number of ranking parameters added after the pre-existing prior.
    if mode in ("shortest","old_cost","random","old_random","previous","old_extended","counts","count_cost"):return 0
    if mode.startswith(("thin-","full-"))or mode=="size_cost":return 176
    if mode=="mean":return 3*20497
    if mode=="consensus":return 20497+176
    return 20497


def choose():
    root=experiment.directory("development","crossfit").parent
    destination=root/"choice.json"
    require(not (root/"transfer").exists(),"Do not use the test to select a challenger")
    path=R/"development/outcomes.json"
    summary=read(path)
    require(sha(distribution_compare.__file__)==summary["code"],"Changed grading")
    scored=summary["tabulation"]
    def key_for(m):
        a,b,c=scored[m]["hits"]
        return (-sum([a,b,c]),-c,-a,complexity(m),m)
    order=sorted(scored,key=key_for)
    alternatives=[dict(name=m,hits=scored[m]["hits"],joint=-key_for(m)[0],parameters=complexity(m))for m in order]
    print(alternatives[:6])
    print("choice",seal(destination,dict(primary=order[0],source=sha(path),rank=alternatives,
                 selection=sha(__file__),contract=sha(SCORE),no_test_use=True)))


if __name__=="__main__":choose()
