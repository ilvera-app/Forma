"""Compile reusable type/binding schedules. Do not retain source rows or goals in caches."""
from functools import lru_cache
import heapq,itertools
from collections import defaultdict
from . import discover as d,assemble as a
from .paths import canonical

class Engine:
    def __init__(self,library=()):
        self.bank=tuple((tuple(tuple(p)for p in t["ops"]),t["credit"])for t in library)
        self.schedule=lru_cache(1024)(self._schedule)
        self.routes=lru_cache(256)(self._routes)
        self.primitives=lru_cache(1024)(self._primitives)

    def _routes(self,alphabet,depth):
        result=[]
        for h,(path,credit)in enumerate(self.bank):
            if len(path)>depth:continue
            for route in d.bind(path,(),alphabet):
                result.append((max(.55,d.cost(route)*.78-credit),route,h))
        return result

    def _primitives(self,seq,length,chars,out):
        # Only the length bound and the order of punctuation affect primitive enumeration.
        proxy=(chars,)if not seq else ("a"*length,)
        if not seq:
            proxy=(tuple(range(length)),)
            return list(d.choices(proxy,out))
        ops=list(d.choices(proxy,out))
        cuts=[p for p in ops if p[0][0]=="slice"]
        ops=[p for p in ops if p[0][0]!="slice"]
        for sep in chars:
            ops.append((("split",sep),.98))
            for repl in out:
                if repl!=sep:ops.append((("replace",sep,repl),1.24))
        return ops+cuts

    def _schedule(self,seq,length,chars,out,depth,last,attention):
        actions=[]
        if depth:
            alphabet=tuple(dict.fromkeys((*chars,*out)))
            actions.extend(self.routes(alphabet,depth))
        prices=dict(attention)
        for op,price in self.primitives(seq,length,chars,out):
            if last==op[0]:continue
            actions.append((price-prices.get(op[0],0.),(op,),-1))
        # Preserve the generation order for exact tie-breaking.
        return tuple(actions)

    def grow(self,rows,budget=d.BUDGET,attention=None,depth=4):
        columns=list(zip(*(x for x,y in rows),strict=True))
        targets=tuple(y for x,y in rows)
        out=("",*d.punctuation(targets))
        att=tuple(sorted((attention or {}).items()))
        agenda=[(0.,j,j,(),col,(),-1)for j,col in enumerate(columns)]
        ticket=len(agenda)
        seen=set();emitted=set();hits=defaultdict(list)
        work=expanded=retrieved=0
        while agenda and work<budget:
            weight,_,j,prefix,values,steps,origin=heapq.heappop(agenda)
            ops=prefix+steps
            if (j,ops)in emitted or work+len(steps)>budget:continue
            emitted.add((j,ops))
            try:
                for op in steps:
                    work+=1
                    if len(values)==2:
                        values=(d.apply(values[0],op),d.apply(values[1],op))
                        if len(values[0])>512 or len(values[1])>512:raise ValueError("Size")
                    else:
                        values=tuple(d.apply(v,op)for v in values)
                        if any(len(v)>512 for v in values):raise ValueError("Size")
            except d.ERRORS:continue
            if origin>=0:retrieved+=1
            seq=isinstance(values[0],str)
            if seq and any(values) and all(t in y for t,y in zip(values,targets)):
                if len(set(values))>1 or values==targets:
                    prior=0. if origin<0 else self.bank[origin][1]
                    score=1.1+d.cost(ops)-min(.98,prior)+.025*len(d.expr(j,ops))
                    hits[values].append((score,j,ops,origin))
            if values in seen or len(ops)>=depth:continue
            seen.add(values)
            if expanded>=96:continue
            expanded+=1
            expand=depth-len(ops)if self.bank and seq and len(ops)<=1 else 0
            chars=d.punctuation(values)if seq else ()
            size=min(16,min(map(len,values)))
            last=ops[-1][0]if ops and ops[-1][0]in d.CASES else None
            for price,route,h in self.schedule(seq,size,chars,out,expand,last,att):
                heapq.heappush(agenda,(weight+price,ticket,j,ops,values,route,h if h>=0 else origin))
                ticket+=1
        for matches in hits.values():matches.sort(key=lambda t:(t[0],t[1],repr(t[2])))
        return hits,dict(attempts=work,expanded=expanded,retrieved=retrieved)

    def predict(self,rows,budget=d.BUDGET,attention=None):
        rows=sorted(rows,key=canonical)
        hits,work=self.grow(rows,budget,attention)
        ranked,stats=a.assemble(rows,hits,attention)
        return dict(ranked=ranked,single=a.single(rows,hits),**work,**stats)
