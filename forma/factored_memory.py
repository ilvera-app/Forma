"""Infer a compact hidden memory per observed coordinate using only measured action histories.
An edge may depend on the current sensor context. The dependency is learned, never specified.
"""
from itertools import product,combinations
from collections import defaultdict

from pysat.solvers import Solver
from . import dynamics as d
from .paths import require


class Theory:
    """One coloring of the measurement prefix tree. State names are interchangeable within a color."""
    def __init__(self,cut,shape,width,driver=None,solo=False):
        self.cut=cut
        self.driver=driver
        self.solo=solo
        self.shape=shape
        self.n=sum(shape)
        self.width=width
        self.count=0
        self.sat=Solver(name="g4")
        self.switches=[]
        if driver:
            self.context={():0}
            self.switches=[self.new() for _ in range(driver.th.n)]
            self.add([-self.switches[0]])
        self.table={}
        self.nodes={}
        self.last={}
        self.free=[]
        self.palette=(list(range(shape[0])),list(range(shape[0],self.n)))
        self.symbols=[[y for y in range(len(cut)) if cut[y]==b] for b in (0,1)]
        for a in range(width):
            independent=self.new()
            self.free.append(independent)
            for q in range(self.n):
                c=int(q>=shape[0])
                for i,y in enumerate(self.symbols[c]):
                    row=self.one(range(self.n))
                    self.table[q,y,a]=row
                    if i:
                        other=self.table[q,self.symbols[c][0],a]
                        for r,v in row.items():
                            self.add([-independent,-v,other[r]])

    def new(self):
        self.count+=1
        return self.count

    def add(self,clause):self.sat.add_clause(clause)

    def one(self,domain):
        choices={q:self.new() for q in domain}
        self.add(list(choices.values()))
        for x,y in combinations(choices.values(),2):self.add([-x,-y])
        return choices

    def insert(self,path,y):
        c=self.cut[y]
        row=self.one(self.palette[c])
        # Number hidden subtypes by first appearance to eliminate symmetric assignments.
        prev=self.last.get(c,{})
        used={}
        for i,(q,v) in enumerate(row.items()):
            if i:self.add([-v]+([prev[q-1]] if prev else []))
            u=self.new()
            self.add([-v,u])
            if prev:
                self.add([-prev[q],u])
                self.add([-u,v,prev[q]])
            else:self.add([-u,v])
            used[q]=u
        self.last[c]=used
        self.nodes[path]=(y,row)
        if path:
            sensor,parent=self.nodes[path[:-1]]
            if self.driver:
                state=self.context[path[:-1]]
                self.context[path]=self.driver.answer[state,sensor,path[-1]]
                switch=self.switches[state]
                bindings=list(zip(self.symbols[self.cut[sensor]],[[switch],[-switch]]))
            else:bindings=[(sensor,[])]
            for q,x in parent.items():
                for signal,guard in bindings:
                    edges=self.table[q,signal,path[-1]]
                    self.add(guard+[-x]+[edges[r] for r in row])
                    for r,z in row.items():
                        self.add(guard+[-x,-z,edges[r]])
                        self.add(guard+[-x,z,-edges[r]])

    def fit(self,observations,limit=1200):
        for path,y in observations.items():
            if path not in self.nodes:self.insert(path,y)
        def solve(assumptions):
            self.sat.conf_budget(limit)
            return self.sat.solve_limited(assumptions=assumptions)
        # Try an autonomous coordinate first. Allow additional inputs when necessary.
        autonomous=solve(self.free)
        if autonomous:
            self.assumptions=self.free
            return self.read()
        if self.solo:return autonomous
        status=solve([])
        if not status:return status
        answer=self.read()
        fixed=[]
        for w in self.free:
            if solve(fixed+[w]):
                fixed.append(w)
                answer=self.read()
        self.assumptions=fixed
        return answer

    def read(self):
        active=set(self.sat.get_model())
        assignment={}
        for k,row in self.table.items():
            assignment[k]=next(q for q,v in row.items() if v in active)
        for j,switch in enumerate(self.switches):assignment[j,-1,-1]=int(switch in active)
        return assignment

    def alternatives(self,decisions,limit=3):
        temporary=self.new()
        models=[decisions]
        for _ in range(limit):
            block=[-temporary]
            for k,q in models[-1].items():
                if k[1]==-1:block.append((-1 if q else 1)*self.switches[k[0]])
                else:block.append(-self.table[k][q])
            self.add(block)
            self.sat.conf_budget(300)
            if not self.sat.solve_limited(assumptions=[temporary,*self.assumptions]):break
            models.append(self.read())
        self.add([-temporary])
        return models

    def close(self):self.sat.delete()


class Space:
    def __init__(self,cut,width,maximum,driver=None,solo=False):
        self.driver=driver
        self.solo=solo
        self.cut=cut
        self.width=width
        self.shapes=iter((i,n-i) for n in range(2,maximum+1)
                  for i in sorted(range(1,n),key=lambda j:abs(n-2*j)))
        self.th=None
        self.answer=None
        self.timeout=0

    def fit(self,data):
        while True:
            if self.th is None:
                shape=next(self.shapes,None)
                if not shape:return False
                self.th=Theory(self.cut,shape,self.width,self.driver,self.solo)
            answer=self.th.fit(data)
            if answer:
                self.answer=answer
                return True
            if answer is None:self.timeout+=1
            self.th.close()
            self.th=None

    def close(self):
        if self.th:self.th.close()


def compose(parts,assignments):
    """Compile the two learned memory updates, connected through their predicted joint sensor."""
    decode={tuple(s.cut[y] for s in parts):y for y in range(4)}
    states=[(0,0)]
    index={states[0]:0}
    out,table=[],[]
    for state in states:
        y=decode[tuple(int(q>=s.th.shape[0]) for q,s in zip(state,parts))]
        out.append(y)
        row=[]
        for a in range(parts[0].width):
            def edge(i):
                s=parts[i]
                symbol=y
                if s.driver:
                    switch=assignments[i][state[0],-1,-1]
                    symbol=s.th.symbols[s.cut[y]][switch]
                return assignments[i][state[i],symbol,a]
            after=tuple(edge(i) for i in range(len(parts)))
            if after not in index:
                index[after]=len(states)
                states.append(after)
            row.append(index[after])
        table.append(tuple(row))
    return d.Dynamics(tuple(out),tuple(table))


def cuts(reader):
    y0=reader.responses[()]
    prefs=[p for n in range(4) for p in product(range(reader.width),repeat=n)]
    ranked=[]
    for y in range(4):
        if y==y0:continue
        cut=tuple(int(j not in (y0,y)) for j in range(4))
        rows=[tuple(cut[reader.responses[x+t]] for t in ((),(0,),(1,),(2,))) for x in prefs]
        ranked.append((len(set(rows)),rows,cut))
    return [v[-1] for v in sorted(ranked)]

