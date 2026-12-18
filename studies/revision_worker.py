"""Immutable weights loaded before timing. No owner or task definition imported."""
import json,sys,time
from forma import local_revision,analogical,intuition,quick_reason,latent,reciprocal,quick_pair,certified,checked_pair

def ask(x):
    print(json.dumps(dict(query=x)),flush=True)
    return json.loads(input())

if __name__=="__main__":
    start=time.perf_counter_ns()
    analogical.load()
    intuition.load_policy()
    quick_reason.shuffled()
    quick_pair.parameters()
    quick_pair.parameters(True)
    print(json.dumps(dict(ready=time.perf_counter_ns()-start)),flush=True)
    for job in sys.stdin:
        args=json.loads(job)
        mode=args.pop("mode")
        cpu=time.process_time_ns()
        wall=time.perf_counter_ns()
        if mode=="edit":k=local_revision.acquire(ask,**args)
        elif mode=="memory":k=analogical.acquire(ask,**args)
        elif mode=="teacher":k=latent.acquire(ask,**args)
        elif mode in ("guard","proof"):k=certified.acquire(ask,mode=mode,**args)
        elif mode=="checked":k=checked_pair.acquire(ask,**args)
        elif mode=="pair":k=reciprocal.acquire(ask,**args)
        elif mode.startswith("dual_"):k=quick_pair.acquire(ask,mode=mode[5:],**args)
        else:k=quick_reason.acquire(ask,mode=mode,**args)
        print(json.dumps(dict(frozen=k,cpu=time.process_time_ns()-cpu,wall=time.perf_counter_ns()-wall),
                separators=(",",":")),flush=True)
