"""Learn a compact generative program from interventions. No environment imports."""
from __future__ import annotations
from functools import lru_cache
import itertools,math,difflib,collections
import numpy as np

N=8
U=1<<N
BITS=[1<<i for i in range(N)]
FIRST=[0]+BITS
SIZE=np.array([i.bit_count()for i in range(U)],dtype=np.int16)
IDS=np.arange(U,dtype=np.int16)
ORDER=np.array(sorted(range(U),key=lambda x:(x.bit_count(),x)))
MASKS=IDS[:,None]&IDS
DIST=SIZE[IDS[:,None]^IDS]
PAIRS=list(itertools.combinations(range(N),2))
PRESENT=np.array([[(v>>i)&1 for i in range(N)]for v in range(U)],float)
COINCIDE=np.array([PRESENT[:,i]*PRESENT[:,j] for i,j in PAIRS]).T
CONTRAST=np.array([2*PRESENT[:,i]+PRESENT[:,j] for i,j in PAIRS]).T.astype('int16')


@lru_cache(maxsize=6000)
def align(reference,other):
    # Coordinates are created by the data. A gap and a symbol have distinct addresses.
    line=[""]*(2*len(reference)+1)
    if reference==other:
        line[1::2]=reference
        return tuple(line)
    matches=difflib.SequenceMatcher(None,reference,other,autojunk=False)
    for op,a,b,c,d in matches.get_opcodes():
        if op=="insert":
            line[2*a]=other[c:d]
        elif op!="delete":
            n=min(b-a,d-c)
            line[2*a+1:2*(a+n):2]=other[c:c+n]
            if d-c>n:line[2*b]=other[c+n:d]
    assert "".join(line)==other
    return tuple(line)


def columns(obs):
    return [align(obs[0],value) for value in obs.values()]


def partitions(lines):
    # Co-varying symbol positions with different alphabets can share one latent variable.
    groups={}
    for pos,column in enumerate(zip(*lines)):
        vocab={}
        labels=tuple(vocab.setdefault(v,len(vocab))for v in column)
        if len(vocab)>1:groups.setdefault(labels,[]).append((pos,tuple(vocab)))
    return groups


def scopes(masks,labels,extra=0):
    # For every observed contradiction, hit at least one differing input bit.
    ids=np.asarray(masks,dtype=np.int16)
    values=np.asarray(labels,dtype=np.int16)
    left,right=np.nonzero(values[:,None]<values)
    differences=np.unique(ids[left]^ids[right])
    possible=ORDER[np.all(MASKS[ORDER][:,differences]!=0,axis=1)]
    return possible[SIZE[possible]<=SIZE[possible[0]]+extra]


def hypotheses(keys,labels,limit=12):
    ids=np.asarray(keys,dtype=np.int16)
    y=np.asarray(labels,dtype=np.int16)
    candidates=scopes(ids,y)
    # Prefer laws for which the observed projection is as complete as possible.
    items=[]
    for mask in candidates[:36]:
        mask=int(mask)
        table={int(i&mask):int(t)for i,t in zip(ids,y)}
        bits=mask.bit_count()
        items.append((len(table),mask,table))
    items.sort(key=lambda t:(-t[0],t[1]))
    return items[:limit]


def forecast(mask,table):
    known=np.array(sorted(table),dtype=np.int16)
    labels=np.array([table[int(k)]for k in known],dtype=np.int16)
    look=np.full(U,-1,dtype=np.int16)
    look[known]=labels
    z=look[IDS&mask]
    holes=z<0
    if np.any(holes):
        # Closest measured contexts, weighted vote. Unmeasured contexts stay flagged.
        missing=np.unique(IDS[holes]&mask)
        scores=np.power(.18,DIST[missing][:,known].astype(float))@np.eye(len(known),dtype=float)[labels]
        look[missing]=scores.argmax(axis=1)
        z=look[IDS&mask]
    return z,holes


def learn(obs):
    masks=list(obs)
    lines=columns(obs)
    groups=partitions(lines)
    mechanisms=[]
    risk=np.zeros(U)
    ambiguity=np.zeros(U)
    for labels,parts in groups.items():
        h=hypotheses(masks,labels)
        n,mask,table=h[0]
        ys,missing=forecast(mask,table)
        importance=math.sqrt(len(parts))
        risk+=missing*importance
        for _,m,t in h[1:]:
            alt,_=forecast(m,t)
            ambiguity+=(alt!=ys)*importance/len(h)
        mechanisms.append(dict(mask=mask,observed=table,positions=parts,options=len(h)))
    return dict(reference=list(lines[0]),rules=mechanisms),risk,ambiguity


def simulate(program):
    outputs=[list(program["reference"])for i in range(U)]
    for rule in program["rules"]:
        y,_=forecast(rule["mask"],rule["observed"])
        for pos,values in rule["positions"]:
            for dest,label in zip(outputs,y):dest[pos]=values[label]
    return ["".join(v)for v in outputs]


def simple(obs):
    """No learning of interacting scopes. Compose independent changes on the observed baseline."""
    lines=columns({i:obs[i]for i in FIRST})
    outputs=[]
    for x in range(U):
        out=list(lines[0])
        for i,k in enumerate(BITS):
            if k&x:
                for j,v in enumerate(lines[i+1]):
                    if v!=lines[0][j]:out[j]=v
        outputs.append("".join(out))
    return outputs


def classifier(obs):
    """A ridge classifier per aligned output position with first and second order terms."""
    design=np.column_stack([np.ones(U),PRESENT,COINCIDE])
    x=design[list(obs)]
    weights=design@np.linalg.solve(x.T@x+.08*np.eye(x.shape[1]),x.T)
    lines=columns(obs)
    result=[list(lines[0])for j in range(U)]
    for labels,parts in partitions(lines).items():
        y=(weights@np.eye(1+max(labels))[list(labels)]).argmax(axis=1)
        for pos,values in parts:
            for dest,label in zip(result,y):dest[pos]=values[label]
    return ["".join(v)for v in result]


def factors(obs):
    base=align(obs[0],obs[0])
    effects=[]
    for bit in BITS:
        e=align(obs[0],obs[bit])
        support=[j for j,(a,b)in enumerate(zip(base,e))if a!=b]
        changes=[e[j]for j in support]
        chars="".join(changes)
        effects.append((support,[int(not support),len(support),sum(map(len,changes)),len(obs[bit])-len(obs[0]),
            sum(v==""for v in changes),sum(not c.isalnum()for c in chars),int(any(c.isspace()for c in chars)),
            len(set(chars)),max(support,default=0)-min(support,default=0)]))
    rows=[]
    for i,j in PAIRS:
        a,x=effects[i]
        b,y=effects[j]
        inter=len(set(a)&set(b))
        dist=min((abs(p-q)for p in a for q in b),default=len(base))
        rows.append([len(base),dist,dist/max(1,len(base)),inter,sum(not m[0]for m in effects),
                     sum(len(m[0])for m in effects)/N]+[min(u,v)for u,v in zip(x,y)]+[max(u,v)for u,v in zip(x,y)])
    return np.array(rows,dtype='float64')


def influence(world):
    # Used only by the training and grading processes with access to the full truth table.
    # An interaction means that a pair cannot be explained by single changes in that context.
    baseline=simple(dict(enumerate(world)))
    return [int(baseline[BITS[i]|BITS[j]]!=world[BITS[i]|BITS[j]])for i,j in PAIRS]


def disagreement(guess,actual,bitmask,prior):
    if guess==actual:return
    # Assign soft credit for surprises, keeping past interventions separate.
    prior+=.13*COINCIDE[bitmask]/max(1,bitmask.bit_count()-1)


def experiment(obs,available,method,prior=None):
    if method=="uniform":return available[0]
    if method=="coverage":
        # Pure design-of-experiments control. Favor rare configurations without seeing outputs.
        scores=np.zeros(U)
        for j in range(len(PAIRS)):
            h=np.bincount(CONTRAST[list(obs),j],minlength=4)
            scores+=1/(1+h[CONTRAST[:,j]])
    else:
        prog,risk,ambiguity=learn(obs)
        pairs=COINCIDE[list(obs)].sum(axis=0)
        influence0=prior if prior is not None else np.ones(len(PAIRS))
        tests=COINCIDE@(influence0/(1+pairs)**1.8)
        distance=DIST[:,list(obs)].min(axis=1)
        # Shared controls compress multiple potential distinctions into a single paid observation.
        scores=(tests/max(.01,float(tests.max()))+.10*distance+
                1.4*ambiguity/max(1,float(ambiguity.max()))+1.6*risk/max(1,float(risk.max())))
    return max(available,key=lambda a:scores[a])


def interact(query,available,method,budget,transfer=None):
    obs={}
    log=[]
    for x in FIRST:obs[x]=query(x)
    prior=np.ones(len(PAIRS))
    if transfer is not None:
        prior=.04+transfer.predict_proba(factors(obs))[:,1]
    pool=list(available)
    while len(obs)<budget:
        program,_,_=learn(obs)
        x=experiment(obs,pool,method,prior)
        guess=simulate(program)[x]
        truth=query(x)
        pool.remove(x)
        log.append(dict(x=x,before=guess,actual=truth,revised=guess!=truth,rules=len(program["rules"])))
        obs[x]=truth
        if transfer is not None:disagreement(guess,truth,x,prior)
    return obs,log
