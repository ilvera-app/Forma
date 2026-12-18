import json,sys,time
from forma import reciprocal,quick_pair,checked_pair,projected_pair

def ask(x):
    print(json.dumps(dict(query=x)),flush=True)
    return json.loads(input())

if __name__=="__main__":
    start=time.perf_counter_ns()
    quick_pair.parameters()
    print(json.dumps(dict(ready=time.perf_counter_ns()-start)),flush=True)
    for job in sys.stdin:
        args=json.loads(job)
        mode=args.pop("mode")
        cpu=time.process_time_ns()
        wall=time.perf_counter_ns()
        if mode=="checked":k=checked_pair.acquire(ask,**args)
        elif mode=="pair":k=reciprocal.acquire(ask,**args)
        elif mode=="dual_rank":k=quick_pair.acquire(ask,mode="rank",**args)
        else:k=projected_pair.acquire(ask,method=mode,**args)
        print(json.dumps(dict(frozen=k,cpu=time.process_time_ns()-cpu,wall=time.perf_counter_ns()-wall),
                separators=(",",":")),flush=True)
