import json,sys
from forma import hidden_signal,aliases,relational,routing,latent

def ask(x):
    print(json.dumps(dict(query=x)),flush=True)
    return json.loads(input())

def report(k):
    print(json.dumps(dict(branch=k),separators=(",",":")),flush=True)

if __name__=="__main__":
    for job in sys.stdin:
        args=json.loads(job)
        mode=args.pop("mode")
        if mode=="route":k=routing.acquire(ask,**args)
        elif mode in ("live","blind"):k=relational.acquire(ask,mode=mode,**args)
        elif mode=="aliases":k=aliases.acquire(ask,**args)
        elif mode=="hybrid":k=latent.acquire(ask,report_first=report,**args)
        else:k=hidden_signal.acquire(ask,mode=mode,**args)
        print(json.dumps(dict(frozen=k),separators=(",",":")),flush=True)
