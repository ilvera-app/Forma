import json,sys,time
from forma import reciprocal,quick_pair,checked_pair,ordered_pair,aliases,split_memory,refresh_pair,probe_pair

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
        elif mode=="joint":k=aliases.acquire(ask,mode="joint",**args)
        elif mode=="tree":k=split_memory.acquire(ask,**args)
        elif mode in ("repair","refresh"):k=refresh_pair.acquire(ask,method=mode,**args)
        elif mode in ("probe","gated"):k=probe_pair.acquire(ask,method=mode,**args)
        else:k=ordered_pair.acquire(ask,method=mode,**args)
        print(json.dumps(dict(frozen=k,cpu=time.process_time_ns()-cpu,wall=time.perf_counter_ns()-wall),
                separators=(",",":")),flush=True)
