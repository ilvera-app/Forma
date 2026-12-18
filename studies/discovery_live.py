"""Cross-component smoke test, outside all benchmark scores."""
from .discovery_sources import OUT
from forma import discovery_agent as agent
from forma.paths import HOME,require,sha,seal
def test():
    folder=HOME/"examples/routes"
    req="Build the route label using the third field, a slash, and the first field."
    other="Return the depot code for this record."
    first=agent.run(folder,req,remember=True)
    require(first["status"]=="research preview"and first["replay"]["ok"],str(first)[-800:])
    require(first["unseen_checks"]>=1 and any(z["refuted"]for z in first["acquired"]),"No independent correction")
    second=agent.run(folder,other)
    require(second["symbol"]=="depot_code"and second.get("replay",{}).get("ok"),str(second)[-650:])
    protected=agent.run(folder,req,["labels.py"])
    require(protected["status"]=="hold"and "function"not in protected,"Protection failed")
    print(first["function"],len(first["acquired"]),second["function"],second.get("experience"))
    print(seal(OUT/"demo.json",dict(code=sha(agent.__file__),script=sha(__file__),first=first,second=second,
          protected=protected["reason"])))
if __name__=="__main__":test()
