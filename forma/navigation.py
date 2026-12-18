"""Reach useful experiments without the ability to set sensor values."""
import random
from collections import deque
from . import agency,influence
from .paths import require,key


def navigate(step,budget,seed,mode="active",*,bits=8,width=3):
    require(mode in ("active","nearest","walk"),"Unknown navigation")
    person=agency.Character()
    fields=[influence.Field(bits) for _ in range(width)]
    rng=random.Random(seed)
    here=0
    events=[]
    imagined=[]
    while len(events)<budget:
        if mode=="walk":
            route=[width if rng.random()<.04 else rng.randrange(width)]
        else:
            # Replay only observed transitions to reach an unanswered question.
            paths={here:()}
            queue=deque([here])
            while queue:
                x=queue.popleft()
                for a in range(width+1):
                    y=0 if a==width else fields[a].data.get(x)
                    if y is not None and y not in paths:
                        paths[y]=paths[x]+(a,)
                        queue.append(y)
            options=[]
            if mode=="active":
                scores=[influence.priority(f,person.control(),f.weights*0.) for f in fields]
            for x,path in paths.items():
                if len(path)+len(events)>=budget:continue
                for a,f in enumerate(fields):
                    if x in f.data:continue
                    gain=1. if mode=="nearest" else 1.+float(scores[a][x])
                    options.append((gain/(1+len(path)),rng.random(),path+(a,),x))
            if options:
                _,_,route,target=max(options)
                imagined.append([len(events),target,route])
            else:route=[rng.randrange(width)]
        for a in route:
            y=step(a)
            if a!=width:
                f=fields[a]
                if here not in f.data:
                    if mode=="active":
                        view=f.infer()
                        miss=float(view["predictions"][here]!=y)
                        unseen=float(view["unknown"][:,here].mean())
                        doubt=float(view["disagreement"][:,here].mean())
                        person.feel(agency.Experience(unseen,miss,doubt,1.,1-unseen,1-miss,obstruction=miss))
                    f.add(here,y)
                else:require(f.data[here]==y,"Changed world")
            else:require(y==0,"Invalid reset")
            events.append([here,a,y])
            here=y
    packet=dict(mode=mode,fields=[f.pack() for f in fields],events=events,goals=imagined)
    return dict(packet,digest=key(packet))
