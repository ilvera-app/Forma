"""Post-score intervention. Extra budget, never benchmark credit."""
import json,zlib
from .routing import device,OUT
from .coupling_owner import challenges
from forma import coordinates as co,dynamics as d,grounded as g
from forma.paths import *

def replay(i,prefix,m,extra):
    def observe(x):
        if r.events+len(x)>2000:raise co.StopActions
        return m.forecast(x)
    r=d.Instrument(3,observe,key(i),384+len(prefix)*extra)
    r.responses={tuple(x):y for x,y in prefix}
    r.events=0 if extra else sum(len(x) for x,y in prefix)
    s=d.Student(r)
    try:s.learn(seed=5194+i)
    except co.StopActions:pass
    return s.model,r

def main():
    scores=read(OUT/"scores.json")
    results=[]
    for i in range(24,48):
        k=json.loads(zlib.decompress((OUT/f"{i:02}.z").read_bytes()))["permuted-route"]
        require(k["route"]=="joint","Expected switch")
        env,enc=device(i)
        m=d.Dynamics(tuple(enc[y] for y in env.output),env.transitions)
        from unittest.mock import patch
        from forma import routing
        entry=[]
        learned=d.Student.learn
        def log(self,*args,**kwargs):
            if type(self) is d.Student:entry.append(self.reader.cost)
            return learned(self,*args,**kwargs)
        with patch.object(d.Student,"learn",log):
            rerun=routing.acquire(m.forecast,key(["r",i]),enc[i%4],i+5194)
        require(key(rerun)==key(k) and len(entry)==1,"Failed reconstruction")
        prefix=k["records"][:entry[0]]
        baseline,r=replay(i,prefix,m,False)
        if baseline.pack()!=k["model"] or r.transcript()["observations"]!=k["records"]:
            results.append(dict(device=i,reproduced=False))
            continue
        model,stream=replay(i,prefix,m,True)
        bad=sum(model.forecast(x)!=y for x,y in stream.responses.items())
        decoded=d.Dynamics(tuple(enc.index(y) for y in model.output),model.transitions)
        after=sum(d.enact(env.forecast,x,g.propose(decoded,bad,x,needs),needs)["passed"]
                  for x,needs in challenges(44971+i,env))
        results.append(dict(device=i,reproduced=True,extra_actions=sum(len(x) for x,y in prefix),
                     original=scores[i]["permuted-original"]["passed"],
                     before=scores[i]["permuted-route"]["passed"],after=after))
    seal(OUT/"switch-cost.json",dict(script=sha(__file__),rows=results))
    print(sum(z["reproduced"] for z in results),{k:sum(z.get(k,0) for z in results)
          for k in ("before","original","after","extra_actions")})
if __name__=="__main__":main()
