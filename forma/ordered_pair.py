"""Factor the response of each latent transition into its own inferred coordinate."""
from . import reciprocal as original,coordinates,dynamics as d,latent,aliases
from .paths import require,read
from . import shape_program
import random
from itertools import product


class Projected(original.Pair):
    def __init__(self,cuts,shapes):
        super().__init__(cuts,shapes)
        self.effects={}
        for (i,q,a,h),domain in self.table.items():
            label=self.var()
            self.effects[i,q,a,h]=label
            for r,v in domain.items():
                self.add([-v,label if r>=shapes[i][0] else -label])

    def insert(self,path,y):
        super().insert(path,y)
        if path:
            for i,cut in enumerate(self.cuts):
                parent=self.nodes[i,path[:-1]][0]
                flag=self.nodes[1-i,path[:-1]][1]
                for q,v in parent.items():
                    for h,g in enumerate((flag,-flag)):
                        label=self.effects[i,q,path[-1],h]
                        self.add([-v,g,label if cut[y] else -label])

    def refine(self,records):
        # The factored label entails the same pairwise response conflict for all pairs.
        pass


def search(reader,seed,*,max_side=8,max_trials=48,method="project",limit=1500):
    rng=random.Random(seed)
    th=None
    graph=prog=None
    tested=unknown=questions=skipped=0
    try:
        for n in range(5):
            for x in product(range(3),repeat=n):reader(x)
        options=shape_program.rank(reader,read(shape_program.POLICY)["expression"]) if method in ("short","learned") else original.options(reader,max_side)
        initial=options[:10 if method in ("short","ten") else max_trials]
        valid=None
        last=reader.cost
        for _,_,cuts,shape in initial:
            if reader.cost!=last:
                valid={frozenset(zip(pair,shapes)) for _,_,pair,shapes in original.options(reader,max_side)}
                last=reader.cost
            if valid is not None and frozenset(zip(cuts,shape)) not in valid:
                skipped+=1
                continue
            th=Projected(cuts,shape)
            tested+=1
            while reader.cost<=reader.budget:
                guess=th.solve(reader.responses,limit=limit)
                if not guess:
                    unknown+=int(guess is None)
                    break
                prog=guess
                graph=original.compile_pair(prog)
                require(all(graph.forecast(x)==y for x,y in reader.responses.items()),"Invalid binding")
                if reader.cost==reader.budget:raise d.Exhausted("Budget")
                probes=[]
                for _ in range(4):
                    alt=th.alternative(guess)
                    if not alt:break
                    path=graph.difference(original.compile_pair(alt))
                    if path:probes.append(path)
                todo=[x+(a,) for x in graph.access.values()for a in range(3) if x+(a,) not in reader.responses]
                rng.shuffle(todo)
                agenda=todo+sorted(set(probes),key=lambda p:(-len(p),p))
                while reader.cost<reader.budget:
                    x=agenda.pop() if agenda else tuple(rng.choices(range(3),k=rng.randint(6,11)))
                    if x in reader.responses:continue
                    questions+=1
                    if any(reader(x[:j])!=graph.forecast(x[:j]) for j in range(1,len(x)+1)):break
            th.s.delete()
            th=None
    except (d.Exhausted,coordinates.StopActions):pass
    finally:
        if th:th.s.delete()
    return graph,dict(pair=prog,trials=tested,unknown=unknown,questions=questions,skipped=skipped)


def acquire(observe,source,preference,seed,*,budget=384,actions=2000,method="project",limit=1500):
    def checked(x):
        if raw.events+len(x)>actions:raise coordinates.StopActions
        return observe(x)
    raw=d.Instrument(3,checked,source,budget)
    m,stats=search(raw,seed,method=method,limit=limit)
    bad=sum(not m or m.forecast(x)!=y for x,y in raw.responses.items())
    before=dict(model=m.pack() if m else None,conflicts=bad,cost=raw.cost,steps=raw.events)
    if bad and method=="recover" and raw.cost<budget and raw.events<actions:
        # Keep all failed evidence, then try general reconstruction with only the balance.
        solver=aliases.Aliases(raw)
        try:solver.investigate(seed)
        except (d.Exhausted,coordinates.StopActions):pass
        m=solver.model
        stats["pair"]=None
    stats["before"]=before
    return latent.signed(dict(source=source,added=raw.cost,steps=raw.events,model=m.pack() if m else None,
                records=raw.transcript()["observations"],conflicts=sum(not m or m.forecast(x)!=y for x,y in raw.responses.items()),**stats))
