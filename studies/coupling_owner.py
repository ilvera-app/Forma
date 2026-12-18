"""Reference devices and post-freeze tests. Never imported by the learner."""
import random
from itertools import product
from forma.dynamics import Dynamics,Need
from forma.paths import require

FAMILIES=("parallel","interacting","rare")
def device(i):
    r=random.Random(842177+i)
    family=FAMILIES[i//24]
    a,b=5+i%3,5+i//3%3
    def mechanism(n):
        cycle=r.randrange(3)
        return [[(q+1)%n if j==cycle else r.randrange(n) for j in range(3)] for q in range(n)]
    def bits(n):
        x=[j%2 for j in range(n)]
        r.shuffle(x)
        return x
    if family=="rare":
        # A specific sequence opens the second light. A miss resets progress.
        length=5+i%3
        pattern=[r.randrange(3) for _ in range(length)]
        b=length+1
        right=[[q+1 if q<length and pattern[q]==j else 0 for j in range(3)]for q in range(b)]
        y=[0]*length+[1]
    else:
        right=mechanism(b)
        y=bits(b)
    x=bits(a)
    left=mechanism(a)
    p=r.randrange(3)
    output=[]
    edges=[]
    for u,v in product(range(a),range(b)):
        output.append(x[u]+2*y[v])
        row=[]
        for j in range(3):
            offset=int(family=="interacting" and j==p and x[u])
            row.append(left[u][j]*b+(right[v][j]+offset)%b)
        edges.append(tuple(row))
    return family,Dynamics(tuple(output),tuple(edges))


def challenges(i,m):
    r=random.Random(171873+i)
    result=[]
    for _ in range(4):
        start=tuple(r.choices(range(3),k=33))
        q0=m.advance(start)
        future=tuple(r.choices(range(3),k=r.randint(1,3)))
        # Require two clauses. Prefer targets that cannot be met in a single action.
        reached={q0:0}
        for depth in range(1,6):
            for q in list(reached):
                for nxt in m.transitions[q]:
                    reached.setdefault(nxt,depth)
        labels={}
        for q,depth in reached.items():
            label=(m.output[q],m.forecast(future,q))
            labels.setdefault(label,depth)
        choices=[label for label,d in labels.items() if d>=2] or [label for label,d in labels.items() if d]
        require(choices,"No nontrivial goal")
        now,then=r.choice(choices)
        result.append((start,(Need("current",(),(now,)),Need("after probe",future,(then,)))))
    return result
