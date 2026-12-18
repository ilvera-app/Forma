"""Replay the unified public entry point and verify that the structural arm is preserved."""
from .bridge_trial import *
from .adaptive_bridge import solve
from .workcells import make,readout,evaluate
from .bridge import compile_python

def replay(i):
    p=freeze()
    for family in p["families"]:
        g=make(family,p["seeds"][i])
        data=load(STORE/family/f"{i:02}.bin")["answers"]["reuse"]
        calls=iter(data["queries"])
        def ask(w,x):
            u,v,y=next(calls)
            require(tuple(u)==w and x==v,"changed experiment")
            return y
        result=solve(ask,i+191313)
        require(next(calls,None)is None and result["release"]==data["packet"]["release"]
                and result["model"]==data["packet"]["model"],"unified API changed the result")
        program=compile_python(result["model"])
        env={"__builtins__":dict(sum=sum,enumerate=enumerate)}
        exec(compile(program,"<test>","exec"),env)
        edges,ys=evaluate(result["model"])
        # Exercise every reachable output rule in emitted source.
        todo=[(0,())]
        seen={0}
        for j,w in todo:
            for x in range(0,4096,31):
                require(env["predict"](w,x)==ys[j,x],"unfaithful emitter")
            for a,t in enumerate(edges[j]):
                if t not in seen:
                    todo.append((t,w+(a,)))
                    seen.add(t)
    return len(p["families"])

if __name__=="__main__":
    with ProcessPoolExecutor(5)as pool:print("replayed",sum(pool.map(replay,range(len(freeze()["seeds"])))))
