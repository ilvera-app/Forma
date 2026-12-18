"""Learn one executable resettable predicate. No evaluator or test fixtures imported."""
from .unified import run,Session
from .transfer_rules import Hybrid
from .reason import STATES,BITS,X
import random

def compile_python(model):
    """Emit a pure function. Its only constants are the learned rules and state transitions."""
    return "\n".join(["def predict(actions, flags):",
        "    edges = "+repr(tuple(map(tuple,model["edges"]))),
        "    state = 0",
        "    for action in actions:",
        "        state = edges[state][action]",
        "    rule = "+repr(tuple(model["rules"]))+"[state]",
        "    if rule[0] == 'local':",
        "        code = sum(((flags >> j) & 1) << i for i, j in enumerate(rule[1]))",
        "        return rule[2][code]",
        "    index = 0",
        "    for k, row in enumerate(rule[1]):",
        "        index = row[index][(flags >> k) & 1]",
        "    return index",""])

def plan(model,requirements):
    # Return the shortest action path satisfying every observed preference.
    seen={0}
    queue=[(0,())]
    for i,w in queue:
        if all(run(model,w,x)==y for x,y in requirements):return w
        for a,j in enumerate(model["edges"][i]):
            if j not in seen:
                queue.append((j,w+(a,)))
                seen.add(j)
    return None

def neighbors(m,history):
    # Stronger temporal readout than an all-zero prediction. Pool observations
    # reaching the same learned state and interpolate by Hamming distance.
    cells=[{} for _ in m["edges"]]
    for w,data in history.items():
        i=0
        for a in w:i=m["edges"][i][a]
        cells[i].update(data)
    weights=X.sum(1)
    rules=[]
    for data in cells:
        best=STATES*0+13
        answers=STATES*0
        for x,y in data.items():
            d=weights[STATES^x]
            better=d<best
            best[better]=d[better]
            answers[better]=y
        rules.append(["local",list(range(12)),answers.tolist()])
    return dict(edges=m["edges"],rules=rules)

def learn(observe,seed=0,mode="reuse",budget=1200):
    cls=Hybrid if mode in ("reuse","wide","panel","novote")else Session
    validation=96
    if budget<256:raise ValueError("budget too small")
    engine=cls(observe,budget-validation,seed,mode)
    model=engine.train()
    if mode=="temporal":model=neighbors(model,engine.log)
    errors=sum(run(model,w,x)!=y for w,c in engine.log.items()for x,y in c.items())
    # Freeze the proposal. Pay for new observations and record failure without retraining.
    rng=random.Random(seed+87713)
    engine.budget=budget
    misses=0
    while engine.n<budget:
        w=tuple(rng.choices(range(4),k=rng.randint(0,20)))
        x=rng.randrange(4096)
        if x in engine.log.get(w,{}):continue
        misses+=run(model,w,x)!=engine.ask(w,x)
    varied=len({v for c in engine.log.values()for v in c.values()})>1
    return dict(model=model,release=not errors and not misses and varied,misses=misses,errors=errors,
          varied=varied,diagnostics=engine.stats,probes=engine.n,work=engine.steps,
          witnesses=engine.witness,splits=engine.tree.splits,challenges=engine.challenges,
          bindings=getattr(engine,"uses",[]),snapshots=[(q,s,len(m["edges"]))for q,s,m in engine.versions])
