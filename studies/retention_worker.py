"""Anonymous worker, one process per policy per independent history."""
import json,sys
from forma.paths import canonical,key,require
from forma.retention import Memory


def send(data):
    print(canonical(data).decode(),flush=True)


def ask(x):
    send(dict(query=x))
    return json.loads(input())


if __name__=="__main__":
    setup=json.loads(input())
    memory=Memory(**setup)
    send(dict(ready=True))
    for line in sys.stdin:
        job=json.loads(line)
        if "save" in job:
            snap=memory.snapshot()
            saved=canonical(snap)
            check=Memory(**setup)
            check.restore(json.loads(saved))
            require(canonical(check.snapshot())==saved,"Checkpoint failed")
            check.pools=memory.pools
            memory=check
            send(dict(saved=snap))
        else:
            pairs=[(tuple(x),y)for x,y in job["pairs"]]
            send(dict(result=memory.answer(pairs,ask)))
