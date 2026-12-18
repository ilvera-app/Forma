"""Differential checks beyond the timing set. Synthetic graphs include unusual widths and effects."""
import random
from collections import Counter
from forma import dynamics as d,reflex
from forma.paths import HOME,seal,sha,require

def main():
    rng=random.Random(3998131)
    count=Counter()
    for i in range(60):
        width=rng.randint(1,4)
        n=rng.randint(4,30)
        m=d.Dynamics(tuple(rng.choice((0,1,2,12) if i%7==0 else (0,1,2)) for q in range(n)),
              tuple(tuple(rng.randrange(n) for _ in range(width)) for q in range(n)))
        index=reflex.Index(m)
        for j in range(24):
            kind=j%6
            path=tuple(rng.choices(range(width),k=rng.randint(1,12)))
            starts=[path]
            if kind==1:
                alternates=[x for q,x in m.access.items() if m.output[q]==m.forecast(path)]
                starts.append(rng.choice(alternates))
            allowed=tuple(range(width))
            if kind==2:allowed=allowed[::-1]
            goals=[d.Need(str(t),tuple(rng.choices(allowed,k=4 if kind==3 else rng.randint(0,3))),
                     (rng.randrange(4),),bool(rng.randrange(2))) for t in range(rng.randint(1,3))]
            options=dict(limit=rng.randint(0,5),throughout=goals[:1] if kind==4 else (),
                         max_work=3 if kind==5 else 12000)
            a=d.policy(m,starts,goals,allowed,**options)
            b=index.policy(starts,goals,allowed,**options)
            for item in (a,b):item.pop("visited")
            require(a==b,"Planner mismatch")
            count["decisions"]+=1
            count["plans" if a["plan"] else "holds"]+=1
    seal(HOME/"results/intuition/differential.json",dict(script=sha(__file__),planner=sha(reflex.__file__),
          decisions=dict(count)))
    print(count)

if __name__=="__main__":main()
