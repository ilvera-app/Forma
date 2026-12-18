"""An authorized training-free intervention. Never return the final checks."""
from .common_sources import *
if __name__=="__main__":
    require(sha(LOCAL/"primary.json")==read(OUT/"primary-freeze.json")["answers"],"No frozen primary")
    obs=read(LOCAL/"visible.json")
    replies={}
    for i in range(2):
        f=LOCAL/f"oracle-{i}.json"
        require(sha(f)==read(OUT/f"owner-{i}.json")["responses"],"Changed evidence")
        for k,r in read(f).items():
            require(1<=len(r["help"])<=6 and r["unseen"],"Missing test")
            require(not set(key(x)for x,y in obs[k]+r["help"])&set(key(x)for x,y in r["unseen"]),"Repeated call")
            replies[k]=r["help"]
    print(len(replies),sum(map(len,replies.values())),seal(OUT/"extra.json",dict(script=sha(__file__),
        source=sha(OUT/"primary-freeze.json"),data=seal(LOCAL/"extra.json",replies))))
