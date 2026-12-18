"""Only numeric interventions and model packets cross the pipe."""
import json,sys
from forma.influence import acquire

def ask(a,x):
    print(json.dumps([a,x]),flush=True)
    return json.loads(input())

if __name__=="__main__":
    for line in sys.stdin:
        job=json.loads(line)
        model=acquire(ask,**job)
        print(json.dumps(model,separators=(",",":")),flush=True)
