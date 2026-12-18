"""Known-task diagnostic. Use identical checkpoints, keep the newer probe set separate."""
from .carry_data import OUT,LOCAL
from .common_guest import oracle
from .common_verify import items
from .common_sources import LOCAL as P
from .carry_predict import run
from forma.paths import *
import sys
DATA=LOCAL/"replay";RESULT=OUT/"replay"
def prepare():
    bank={**items(),**oracle()}
    obs=read(P/"visible.json");held=read(P/"held.json")
    fresh={k:v for i in range(4)for k,v in read(P/f"fresh-{i}.json").items()}
    public={};future={}
    for k,test in fresh.items():
        past=bank[k]["help"]+bank[k]["unseen"]
        if len(past)<6:continue
        public[k]=obs[k]+past[:6]
        unseen=held[k]["rest"]+past[6:]+test
        require(not set(key(x)for x,y in public[k])&{key(x)for x,y in unseen},"Duplicate")
        future[k]=dict(rows=unseen,fresh=False,varying=len({key(y)for x,y in unseen+public[k]})>1,
                    source=[held[k]["source"],held[k]["name"]],extra=len(test))
    hashes={str(step):seal(DATA/f"visible-{step}.json",{k:v[:step]for k,v in public.items()})for step in (2,4,8)}
    print(len(public),seal(RESULT/"split.json",dict(script=sha(__file__),n=len(public),shown=hashes,hidden=seal(DATA/"later.json",future))))
if __name__=="__main__":
    if sys.argv[1]=="prepare":prepare()
    else:run(int(sys.argv[1]),DATA,RESULT)
