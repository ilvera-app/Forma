from forma import gap_search as g
import json,sys

def ask(x):
    print(json.dumps(dict(query=x)),flush=True)
    return json.loads(input())

if __name__=="__main__":
    g.memory.skills()
    for line in sys.stdin:
        job=json.loads(line)
        if job["mode"]=="initial":k=g.search(7,job["pairs"])
        else:k=g.acquire(job["pairs"],job["seed"],ask,job["mode"])
        print(json.dumps(k),flush=True)
