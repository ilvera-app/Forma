"""Post-hoc safety evaluation. Do not treat this as new independent evidence."""
from .induction import *
from . import critic
from .relations import extract
from studies.horizon_index import open_tree,open_db,zlib
import contextlib,itertools


def exhaustive():
    checked=0
    distinguished=0
    for size in range(1,5):
        d=range(size)
        for g in itertools.product(d,repeat=size):
            if not all(g[g[i]]==g[i]for i in d):continue
            for f in itertools.product(d,repeat=size):
                h=tuple(i if f[i]==i else g[i]for i in d)
                require(all(h[h[i]]==h[i]for i in d),"Lost idempotence")
                require(all(f[i]!=i or h[i]==i for i in d),"Changed old fixed point")
                checked+=1
                distinguished+=int(h!=g)
    return dict(pairs=checked,distinct=distinguished)


def run():
    doc=read(OUT/"development.json")
    r=next(t for t in read(LOCAL/"requests.json")if t["id"]==DEV)
    paths=dict(open_tree(r["repo"])[DEV])
    with contextlib.closing(open_db(r["repo"]))as con:
        def load(path):
            if path not in paths:return
            f=con.execute("select code from sources where hash=?",(paths[path],)).fetchone()
            return zlib.decompress(f[0]).decode()if f else None
        answer=critic.preview(r["brief"],load)
    require(answer["status"]=="needs evidence"and answer["patch"]is None,"Failed to block")
    controls=[r["brief"].replace("should be idempotent","may be relevant"),
              r["brief"].replace("Fine","Wrong"),r["brief"].replace("Bad","Fine"),
              r["brief"].replace(">>> from","from")]
    require(all(not extract(s) for s in controls),"Unanchored relation")
    proof=exhaustive()
    seal(OUT/"guard.json",dict(posthoc=True,source=sha(__file__),critic=sha(critic.__file__),law=sha(OUT/"development.json"),
          controls=len(controls),proof=proof,decision=answer))
    print(proof,answer["review"])


if __name__=="__main__":run()
