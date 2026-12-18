from forma.navigation import navigate
import json,sys

def step(a):
    print(a,flush=True)
    return int(input())

if __name__=="__main__":
    for job in sys.stdin:
        print(json.dumps(navigate(step,**json.loads(job)),separators=(",",":")),flush=True)
