"""Abstract shared subprograms and vary one learned integer binding at a time."""
from collections import defaultdict,Counter
from . import discover as d
from .paths import key,require

def learn(old,episodes):
    # Credit the exact sequence and its prefixes only for verified observations.
    proof=defaultdict(set)
    for task,parts,rows in episodes:
        require(all(d.execute(parts,x)==y for x,y in rows),"Unsound episode")
        for i,program in parts:
            if i<0:continue
            program=tuple(tuple(s)for s in program)
            for n in range(2,len(program)+1):
                effect=[d.execute([(i,program[:n])],x)for x,y in rows]
                if None in effect or len(set(effect))<2:continue
                proof[d.template(program[:n])].add(task)
    library={tuple(tuple(op)for op in item["ops"]):dict(ops=item["ops"],credit=item["credit"],origin="initial")
             for item in old}
    fresh=[]
    for path,tasks in sorted(proof.items(),key=lambda z:(-len(z[1]),repr(z[0]))):
        if path not in library:
            library[path]=dict(ops=path,credit=.76,origin="transferred")
        library[path]["evidence"]=sorted(tasks)
        fresh.append(path)
    variants=defaultdict(dict)
    for path in fresh:
        for i,op in enumerate(path):
            for j,value in enumerate(op):
                if type(value)is int:
                    variable=op[:j]+("?",)+op[j+1:]
                    t=path[:i]+(variable,)+path[i+1:]
                    variants[t][value]=path
    rules=[]
    for shape,observed in sorted(variants.items(),key=lambda z:repr(z[0])):
        if len(observed)<3:continue
        support=set().union(*(proof[p]for p in observed.values()))
        if len(support)<5:continue
        # The shape is induced, and the range comes from the existing primitive constructors.
        idx=next(i for i,op in enumerate(shape)if "?"in op)
        slot=shape[idx].index("?")
        opcode=shape[idx][0]
        domain=set()
        for data in [("a"*20,),(tuple(range(20)),)]:
            for op,_ in d.choices(data,("",)):
                if op[0]==opcode and len(op)>slot and type(op[slot])is int:domain.add(op[slot])
        rules.append(dict(shape=shape,support=sorted(support),seen=sorted(observed),domain=sorted(domain)))
        for v in sorted(domain,key=lambda v:(abs(v),v)):
            path=tuple(tuple(v if q=="?"else q for q in op)for op in shape)
            if path not in library:
                library[path]=dict(ops=path,credit=.98,origin="extrapolated",rule=len(rules)-1)
    return list(library.values()),rules

def select(plan):
    return next(iter(plan["ranked"]),None)

def query(plans,inputs):
    # Score the expected split over programs. Missing predictions count as an information gap.
    if not inputs:return None
    gap=any(not p["ranked"]for p in plans)
    def score(x):
        total=0.
        for p in plans:
            candidates=p["ranked"]
            if not candidates:continue
            buckets=Counter(d.execute(r["parts"],x)for r in candidates)
            total+=1-sum((n/len(candidates))**2 for n in buckets.values())
        return total
    scores=[score(x)for x in inputs]
    if not gap and max(scores)<=1.e-9:return None
    return scores.index(max(scores))

def correct(engine,predictions,shown,reply,budget=1200):
    if reply is None:return [select(p)for p in predictions],[],0
    x,expected=reply
    chosen=[];actions=[];cost=0
    for j,(p,y)in enumerate(zip(predictions,expected,strict=True)):
        matches=[r for r in p["ranked"]if d.execute(r["parts"],x)==y]
        if matches:
            chosen.append(matches[0])
            actions.append("confirmed"if matches[0]==select(p)else "switched")
        else:
            rows=[[v,values[j]]for v,values in shown]+[[x,y]]
            result=engine.predict(rows,budget)
            cost+=result["attempts"]
            chosen.append(select(result))
            actions.append("new"if chosen[-1]else "held")
    return chosen,actions,cost
