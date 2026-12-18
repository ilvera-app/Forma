"""An isolated evidence owner, separate from the learner. Authorize one answer per arm."""
from .discovery_sources import *

def main():
    pin=read(OUT/"freeze.json");split=read(OUT/"split.json")
    require(pin["choices"]==sha(LOCAL/"answers.json")and pin["split"]==sha(OUT/"split.json"),"No frozen plans")
    require(split["hidden"]==sha(LOCAL/"hidden.json")and split["queries"]==sha(LOCAL/"queries.json"),"Different evidence")
    plans=read(LOCAL/"answers.json");queries=read(LOCAL/"queries.json");test=read(LOCAL/"hidden.json")
    evidence={};log={}
    for arm in ("fixed","active"):
        evidence[arm]={}
        for i,calls in queries.items():
            pos=0 if arm=="fixed"else plans[i]["initial"]["query"]
            if pos is None:continue
            require(0<=pos<len(calls)<len(test[i])and calls[pos]==test[i][pos][0],"Outside query bank")
            evidence[arm][i]=test[i][pos]
        log[arm]=dict(count=len(evidence[arm]),data=seal(LOCAL/f"reply-{arm}.json",evidence[arm]))
    print(seal(OUT/"evidence.json",dict(script=sha(__file__),freeze=sha(OUT/"freeze.json"),arms=log)))
if __name__=="__main__":main()
