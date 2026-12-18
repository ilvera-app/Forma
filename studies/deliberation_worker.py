import json,sys
from forma import deliberation as de,influence

def ask(a,x):
    print(json.dumps([a,x]),flush=True)
    return json.loads(input())

if __name__=="__main__":
    for line in sys.stdin:
        job=json.loads(line)
        if job["mode"]=="live":
            endpoint,log=de.study(ask,**job)
            print(json.dumps(dict(packet=endpoint,log=log),separators=(",",":")),flush=True)
        else:
            k=influence.acquire(ask,**job)
            print(json.dumps(dict(packet=k),separators=(",",":")),flush=True)
