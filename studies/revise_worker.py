import json,sys
from forma.algebra_session import Session
from forma.revise_algebra import Adaptive
from forma.paths import canonical
from .growth_worker import table


def send(data):print(canonical(data).decode(),flush=True)


def ask(word):
    send(dict(query=word))
    return json.loads(input())


if __name__=="__main__":
    data=json.loads(input())
    composites={k for k,_,_ in data["links"]}
    from forma.paths import key
    atoms={table(t) for t in data["tables"] if key(t) not in composites}
    atoms.update(table(r["code"]["delta"])for r in data["archive"]if r)
    online=Adaptive(atoms)
    static=Adaptive(atoms)
    stored={}
    send(dict(atoms=len(atoms)))
    for line in sys.stdin:
        job=json.loads(line)
        if "save" in job:
            send(dict(atoms=sorted(online.atoms),learned=stored,links=online.links))
            break
        mode=job["mode"]
        s=online if mode=="adaptive" else static if mode=="static" else Adaptive(()) if mode=="checked" else Session(())
        p=s.answer({tuple(x):y for x,y in job["pairs"]},mode,ask)
        if mode=="adaptive" and p["code"]:stored[key(p["code"])]=p["code"]
        send(dict(frozen=p))
