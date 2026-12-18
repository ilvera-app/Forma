"""Copy the development choice to an isolated experimental role. Preserve previous weights."""
from __future__ import annotations

from .distribution_compare import *
from . import interventions
from forma import distribution


def export():
    decision=interventions.directory("development","crossfit").parent/"choice.json"
    vote=read(decision)
    primary=vote["primary"]
    require(vote["no_test_use"]and vote["source"]==sha(R/"development/outcomes.json")and
            primary=="full-0","Different selection")
    policy=student(primary)
    tag=read(PARAMS/(primary+".json"))
    stem=MODELS/"intervention.npz"
    confirmation=stem.with_suffix(".json")
    params=dict(selected=primary,selection=sha(decision),weights=policy.identity,training=tag,
                basis=sha(MODELS/"natural.json"),purpose="development candidate",partitions=sha(REPORT/"inventory.json"))
    require(not stem.exists() or sha(stem)==policy.identity,"Preserve previous parameters")
    value=seal(confirmation,params)
    if not stem.exists():atomic(stem,(WEIGHTS/(primary+".npz")).read_bytes())
    require(sha(stem)==policy.identity,"Different exported model")
    print(primary,value)


if __name__=="__main__":export()
