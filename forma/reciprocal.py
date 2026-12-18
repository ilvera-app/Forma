"""Experimental joint induction of two private memory signals from endpoint-only histories."""
from itertools import product,combinations
import random
from pysat.solvers import Solver
from . import dynamics as d,coordinates,factored_memory as fm,latent
from .paths import require


class Pair:
    def __init__(self,cuts,shapes):
        self.cuts=cuts
        self.shapes=shapes
        self.n=0
        self.s=Solver(name="g4")
        self.add=self.s.add_clause
        self.table={}
        self.nodes={}
        self.prev={}
        self.patterns=[{},{}]
        self.bit={}
        for i,shape in enumerate(shapes):
            for q in range(sum(shape)):
                self.bit[i,q]=self.var()
                if q==0:self.add([-self.bit[i,q]])
                for a,h in product(range(3),range(2)):
                    self.table[i,q,a,h]=self.one(range(sum(shape)))

    def var(self):
        self.n+=1
        return self.n

    def one(self,domain):
        choices={q:self.var() for q in domain}
        self.add(list(choices.values()))
        for a,b in combinations(choices.values(),2):self.add([-a,-b])
        return choices

    def insert(self,path,y):
        for i,shape in enumerate(self.shapes):
            b=self.cuts[i][y]
            start=shape[0] if b else 0
            row=self.one(range(start,start+shape[b]))
            previous=self.prev.get((i,b),{})
            used={}
            flag=self.var()
            self.nodes[i,path]=(row,flag)
            for q,v in row.items():
                if q>start:self.add([-v]+([previous[q-1]] if previous else []))
                u=self.var()
                self.add([-v,u])
                if previous:
                    self.add([-previous[q],u])
                    self.add([-u,v,previous[q]])
                else:self.add([-u,v])
                used[q]=u
                self.add([-v,-flag,self.bit[i,q]])
                self.add([-v,flag,-self.bit[i,q]])
            self.prev[i,b]=used
            if not path:continue
            parent=self.nodes[i,path[:-1]][0]
            other=self.nodes[1-i,path[:-1]][1]
            for q,v in parent.items():
                for h,guard in enumerate((other,-other)):
                    table=self.table[i,q,path[-1],h]
                    self.add([-v,guard]+[table[r] for r in row])
                    for r,z in row.items():
                        self.add([-v,guard,-z,table[r]])
                        self.add([-v,guard,z,-table[r]])

    def refine(self,records):
        # If two one-step response vectors differ, either their memory subtype or the
        # incoming private bit must differ. Add this consequence to speed propagation.
        for i,cut in enumerate(self.cuts):
            for x,y in records.items():
                if x in self.patterns[i] or any(x+(a,) not in records for a in range(3)):continue
                sig=tuple(cut[records[x+(a,)]] for a in range(3))
                this=self.nodes[i,x][0]
                b=self.nodes[1-i,x][1]
                for z,old in self.patterns[i].items():
                    if old==sig or cut[records[z]]!=cut[y]:continue
                    other=self.nodes[i,z][0]
                    c=self.nodes[1-i,z][1]
                    for q,t in this.items():
                        self.add([-t,-other[q],b,c])
                        self.add([-t,-other[q],-b,-c])
                self.patterns[i][x]=sig

    def solve(self,records,limit=1500):
        for x,y in records.items():
            if (0,x) not in self.nodes:self.insert(x,y)
        self.refine(records)
        self.s.conf_budget(limit)
        status=self.s.solve_limited()
        if not status:return status
        return self.read()

    def read(self):
        yes=set(self.s.get_model())
        bits=[[int(self.bit[i,q] in yes) for q in range(sum(sh))] for i,sh in enumerate(self.shapes)]
        rows=[[[[next(r for r,v in self.table[i,q,a,h].items() if v in yes) for a in range(3)]
                  for h in range(2)]for q in range(sum(sh))]for i,sh in enumerate(self.shapes)]
        return dict(cuts=self.cuts,shapes=self.shapes,signals=bits,rows=rows)

    def alternative(self,model):
        var=self.var()
        bad=[-var]
        for (i,q,a,h),row in self.table.items():bad.append(-row[model["rows"][i][q][h][a]])
        for (i,q),v in self.bit.items():bad.append(-v if model["signals"][i][q] else v)
        self.add(bad)
        self.s.conf_budget(300)
        answer=self.read() if self.s.solve_limited(assumptions=[var]) else None
        self.add([-var])
        return answer


def compile_pair(prog):
    symbols={tuple(c[y] for c in prog["cuts"]):y for y in range(4)}
    states=[(0,0)]
    index={states[0]:0}
    out,table=[],[]
    for state in states:
        out.append(symbols[tuple(int(q>=n[0]) for q,n in zip(state,prog["shapes"]))])
        row=[]
        for a in range(3):
            after=tuple(prog["rows"][i][q][prog["signals"][1-i][state[1-i]]][a] for i,q in enumerate(state))
            if after not in index:
                index[after]=len(states)
                states.append(after)
            row.append(index[after])
        table.append(tuple(row))
    return d.Dynamics(tuple(out),tuple(table))


def options(reader,max_side):
    cuts=fm.cuts(reader)
    # Pairwise distinguishable prefixes with equal displays need distinct latent state pairs.
    evidence={}
    for x,y in reader.responses.items():
        for j in range(len(x)+1):evidence.setdefault(x[:j],{})[x[j:]]=y
    cliques=[]
    for y in range(4):
        clique=[]
        for x,row in evidence.items():
            if row.get(())!=y:continue
            if all(any(z.get(t,v)!=v for t,v in row.items()) for z in clique):clique.append(row)
        cliques.append(len(clique))
    choices=[]
    for rank,pair in enumerate(combinations(cuts,2)):
        sides=[]
        for c in pair:
            lower=[]
            for b in (0,1):
                patterns={tuple(c[row[(a,)]] for a in range(3)) for row in evidence.values()
                    if () in row and c[row[()]]==b and all((a,) in row for a in range(3))}
                lower.append(max(1,(len(patterns)+1)//2))
            sides.append([(a,b) for a in range(lower[0],max_side) for b in range(lower[1],max_side+1-a)])
        for p,q in product(*sides):
            if any(p[pair[0][y]]*q[pair[1][y]]<cliques[y] for y in range(4)):continue
            size=sum(p)+sum(q)
            choices.append((size+rank*.45,abs(p[0]-p[1])+abs(q[0]-q[1]),pair,(p,q)))
    return sorted(choices)


def search(reader,seed,*,max_side=8,max_trials=48):
    rng=random.Random(seed)
    hypotheses=None
    th=None
    graph=None
    prog=None
    tested=unknown=questions=0
    try:
        for n in range(5):
            for x in product(range(3),repeat=n):reader(x)
        hypotheses=iter(options(reader,max_side))
        while True:
            if th is None:
                candidate=next(hypotheses,None)
                if candidate is None or tested>=max_trials:break
                th=Pair(*candidate[2:])
                tested+=1
            guess=th.solve(reader.responses)
            if not guess:
                unknown+=int(guess is None)
                th.s.delete()
                th=None
                continue
            prog=guess
            graph=compile_pair(prog)
            require(all(graph.forecast(x)==y for x,y in reader.responses.items()),"Invalid binding")
            if reader.cost==reader.budget:break
            probes=[]
            for _ in range(4):
                alt=th.alternative(guess)
                if not alt:break
                path=graph.difference(compile_pair(alt))
                if path:probes.append(path)
            todo=[x+(a,) for x in graph.access.values()for a in range(3) if x+(a,) not in reader.responses]
            rng.shuffle(todo)
            agenda=todo+sorted(set(probes),key=lambda p:(-len(p),p))
            while reader.cost<reader.budget:
                x=agenda.pop() if agenda else tuple(rng.choices(range(3),k=rng.randint(6,11)))
                if x in reader.responses:continue
                questions+=1
                if any(reader(x[:j])!=graph.forecast(x[:j]) for j in range(1,len(x)+1)):break
    except (d.Exhausted,coordinates.StopActions):pass
    finally:
        if th:th.s.delete()
    return graph,dict(pair=prog,trials=tested,unknown=unknown,questions=questions)


def acquire(observe,source,preference,seed,*,budget=384,actions=2000):
    def checked(x):
        if raw.events+len(x)>actions:raise coordinates.StopActions
        return observe(x)
    raw=d.Instrument(3,checked,source,budget)
    m,stats=search(raw,seed)
    return latent.signed(dict(source=source,added=raw.cost,steps=raw.events,model=m.pack() if m else None,
                records=raw.transcript()["observations"],conflicts=sum(not m or m.forecast(x)!=y for x,y in raw.responses.items()),**stats))
