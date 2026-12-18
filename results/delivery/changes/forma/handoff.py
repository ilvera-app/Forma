"""Carry an exact, remeasured consequence between decisions, within one history."""
from __future__ import annotations

from .concepts import same
from .effects import Connections
from .paths import canonical, digest, key, require
from .proof import translation
from .targets import Unit, finite, guest


def branch(history, project, outcome):
    """Apply a prior decision to memory only. Any change in the input invalidates this step."""
    receipt = history.confirm(outcome)
    require((receipt["project"],receipt["revision"]) == (project.name,project.revision),
            "This proposal belongs to another snapshot")
    selection = outcome.brief["decision"].get("chosen")
    require(selection, "No selected change")
    patches = []
    for path,body in outcome.files.items():
        if path.startswith("preview/"):
            location = path.removeprefix("preview/")
            patches.append((location,project.manifest.get(location),body))
    revised = project.imagine(project.revision,patches)
    require(revised.revision == selection.get("revision",selection.get("version")),
            "The selected snapshot could not be reconstructed")
    return revised,receipt


def compose(history, project, outcome, path, name, calls):
    """Expand simple static calls *after* applying a preview, then run that new unit.

    Only isolated expressions can cross this boundary. No import, file or
    entry point from the inspected project gets executed.
    """
    next_project,origin = branch(history,project,outcome)
    reader = Connections(next_project)
    relation,n = reader.inline(path,name)
    expected = [reader.observe(path,name,x) for x in calls]
    require(all(v is not None for v in expected), "Uncertain composed result")
    unit = Unit(name,tuple(f"x{i}"for i in range(n)),relation,calls)
    (measured,),info = guest().evaluate([unit])
    require(measured is not None and all(same(v,w) for v,w in zip(expected,measured,strict=True)),
            "Composed expression changed in the Python runtime")
    info.pop("seconds",None)
    binary,finite_report = finite(unit)
    claim = translation(unit,binary,calls)
    require(finite_report["equivalent"] and claim["covered"],"Composed target is outside the verified range")
    files = {f"{name}.py":unit.text().encode(), f"{name}.wasm":binary.binary,
             f"{name}.scope.json":canonical(claim)}
    before = Connections(project)
    comparisons=[dict(arguments=list(x),before=before.observe(path,name,x),simulation=y,observed=z)
                 for x,y,z in zip(calls,expected,measured,strict=True)]
    evidence = dict(origin=origin,name=name,path=path,revision=next_project.revision,
                    program=relation.identity,observations=comparisons,
                    claim="static call composition executed as one generated function",
                    interpreter=info,testing=finite_report,translation=claim,
                    files={k:digest(v) for k,v in files.items()})
    return evidence,files


def registered(history, result, context, amount):
    """Recover the actual committed value on every successful held history."""
    origin = history.confirm(result)
    from .life import episode
    status, records = episode(history,origin["checkpoint"])
    require(key(status["hard"]["context"]) == key(context), "The observations came from a different task")
    checks = records["check"][0]
    observed = checks["tests"]
    require(result.brief["decision"]["validated"] and observed and
            len(observed) == len(status["hard"]["possible_pasts"]) and
            all(t["passed"] and t["after"]["cents"] == [amount] and
                t["after"]["committed"] == 1 for t in observed), "A delivery was not demonstrated")
    return dict(origin=origin,context=key(context),cents=observed[0]["after"]["cents"][0],
                initial=[t["before"] for t in observed],final=[t["after"] for t in observed],
                confirmed=len(observed),reservation=key(checks))
