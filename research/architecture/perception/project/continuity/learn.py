from collections import Counter
import itertools,json,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent

def features(previous,current):
    a,b=Counter(previous),Counter(current)
    return {(a[k],b[k],a[k]-b[k],b[k]-a[k]) for k in a.keys()|b.keys()}

def predict(policy,pairs):
    return any(all(x[index]>=cut for index,cut in policy) for x in pairs)

def possibilities(state,page,token=None):
    # Enumerate possible single-row edits. State is keyed, page is anonymous.
    now=Counter(page)
    if Counter(state.values())==now:return [state.copy()]
    outcomes=[]
    for i in ([token] if token is not None else state):
        if i not in state:continue
        rest=Counter(state.values())
        rest[state[i]]-=1
        extra=list((now-rest).elements())
        if len(extra)==1 and not rest-now:
            outcomes.append(dict(state)|{i:extra[0]})
    return outcomes

def train(data):
    samples=[]
    for _,prev,events in data:
        for seq,op,page,_hidden,current,writer,_ in events:
            state={int(k):tuple(v) for k,v in prev.items()}
            anon=list(map(tuple,page))
            actual={int(k):tuple(v) for k,v in current.items()}
            scores=[]
            for ask in (False,True):
                options=possibilities(state,anon,writer if ask else None)
                scores.append(int(ask)+10*int(options!=[actual]))
            samples.append((features(state.values(),anon),scores))
            prev=current
    atoms=list(itertools.product(range(4),range(-1,6)))
    policies=[()]+[(a,) for a in atoms]+list(itertools.combinations(atoms,2))
    def score(p):return sum(s[int(predict(p,x))] for x,s in samples)
    return min((score(p),len(p),p) for p in policies)
if __name__=='__main__':
    assert (D/'protocol.sha256').read_text().strip()==hashlib.sha256((D/'protocol.md').read_bytes()).hexdigest().upper()
    raw=(D.parent/'identity/focus/traces.json').read_bytes()
    cost,_,policy=train(json.loads(raw))
    print('training loss',cost,'policy',policy,'features old/new/old-new/new-old')
    model=dict(training=hashlib.sha256(raw).hexdigest(),policy=policy)
    (D/'model.json').write_text(json.dumps(model))
    (D/'model.sha256').write_text(hashlib.sha256((D/'model.json').read_bytes()).hexdigest())
