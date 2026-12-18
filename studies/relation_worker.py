"""Only JSON measurements and the public contract cross the process boundary."""
import json,sys
from forma import relational,routing,coordinates

def send(obj):
    print(json.dumps(obj,separators=(",",":")),flush=True)

def ask(x):
    send(dict(query=x))
    return json.loads(input())

if __name__=="__main__":
    for line in sys.stdin:
        job=json.loads(line)
        mode=job.pop("mode")
        if mode=="route":k=routing.acquire(ask,**job)
        elif mode=="original":k=coordinates.acquire(ask,mode=mode,**job)
        else:k=relational.acquire(ask,mode=mode,**job)
        send(dict(frozen=k))
