"""The fixed policy may use only the authorized reply for this task and this arm."""
from .discovery_predict import library
from .discovery_sources import *
from forma import assemble as a
from concurrent.futures import ProcessPoolExecutor

def init():
    global bank
    bank=library()

def revise(item):
    q,obs,reply=item
    if reply is None:return dict(chosen=next(iter(q["ranked"]),None),added=0,mode="no question")
    return a.correct(q,obs,reply,bank)

def main(arm):
    permission=read(OUT/"evidence.json")
    frozen=read(OUT/"freeze.json")
    require(sha(OUT/"freeze.json")==permission["freeze"]and sha(a.__file__)==frozen["runtime"],"Changed plan")
    require(sha(LOCAL/"answers.json")==frozen["choices"]and sha(LOCAL/"visible.json")==read(OUT/"split.json")["visible"],"Changed inputs")
    path=LOCAL/f"reply-{arm}.json"
    require(sha(path)==permission["arms"][arm]["data"],"Changed reply")
    public=read(LOCAL/"visible.json");goals=read(LOCAL/"queries.json");evidence=read(path)
    plans=read(LOCAL/"answers.json")
    with ProcessPoolExecutor(4,initializer=init)as pool:
        payload=[(plans[k]["initial"],public[k],evidence.get(k))for k in goals]
        estimates=dict(zip(goals,pool.map(revise,payload),strict=True))
    print(arm,seal(OUT/f"revisions-{arm}.json",dict(script=sha(__file__),permission=sha(OUT/"evidence.json"),
          answers=seal(LOCAL/f"changed-{arm}.json",estimates))))
if __name__=="__main__":main(sys.argv[1])
