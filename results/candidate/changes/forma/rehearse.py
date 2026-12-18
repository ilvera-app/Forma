"""World-independent counterfactual exploration. No event names, labels or target programs."""
from __future__ import annotations

from collections import Counter
import math
import random
from .dynamics import word
from .paths import require


def changes(original,rng,width):
    """Intervene on timing, position, order and participants of a remembered sequence."""
    n=len(original)
    positions=list(range(n+1))
    rng.shuffle(positions)
    for k in positions:
        x=original[:k]
        y=original[k:]
        yield x+(rng.randrange(width),)+y
        if k<n:
            yield x+y[1:]
            yield x+(rng.randrange(width),)+y[1:]
            yield x+(y[0],)+y
        if k+1<n:
            yield x+(y[1],y[0])+y[2:]
    for _ in range(n):
        i,j=sorted(rng.sample(range(n+1),2))
        yield original[:i]+original[j:]
        yield original[:j]+original[i:]


def experience(student,history,*,seed=1337,maximum=384,drive=.5):
    """Propose new questions. Only a response from the outside instrument can teach a split."""
    require(0<=drive<=1 and 0<=maximum<=20000,"Invalid reflection budget")
    rng=random.Random(seed)
    reader=student.reader
    for x in history:
        yield word(x,reader.width)
    probes=0
    visited=set()
    # Ask first about rare replies and long experiences, retaining room for broad questions.
    while probes<maximum:
        counts=Counter(reader.responses.values())
        rare=sorted(((x,y)for x,y in reader.responses.items()if x and x not in visited),
                key=lambda r:(counts[r[1]]/(1+drive*math.log1p(len(r[0]))),len(r[0]),r[0]))[:12]
        if not rare:break
        for seq,observed in rare:
            visited.add(seq)
            current=student.model
            options=[]
            for new in changes(seq,rng,reader.width):
                if len(new)>4096 or new in reader.responses:continue
                answer=current.forecast(new)
                options.append((int(answer!=observed),new))
            # Predictions of invariance are vulnerable to an overlooked future consequence.
            for _,new in sorted(options,key=lambda pair:pair[0]):
                if new in reader.responses:continue
                yield new
                probes+=1
                if probes>=maximum:return


def practice(student,exposure=(),*,seed=1337,drive=.5,maximum=None):
    if maximum is None:
        maximum=min(384,int(student.reader.budget*(.14+.15*drive)))
    targets=experience(student,exposure,seed=seed,maximum=maximum,drive=drive)
    return student.learn("adaptive",seed,examples=targets,exploration=drive)
