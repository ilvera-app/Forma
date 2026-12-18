"""Trusted fixture producer and independent Python execution."""
import random,itertools

def generate(n,edges,seed):
    rng=random.Random(seed)
    ready=[]
    for group in edges:
        items=list(group)
        rng.shuffle(items)
        ready.append([f'b[{i}]' for i in items])
    counter=itertools.count()
    statements=[]
    while any(len(row)>1 for row in ready):
        batch=[]
        for j,row in enumerate(ready):
            if len(row)<2:continue
            updated=[]
            for start in range(0,len(row),8):
                chunk=row[start:start+8]
                wire='v'+str(next(counter))
                expr='not ('+' or '.join('not '+v for v in chunk)+')'
                batch.append(wire+' = '+expr)
                updated.append(wire)
            ready[j]=updated
        rng.shuffle(batch)
        statements.extend(batch)
    rng.shuffle(ready)
    outputs=[row[0] for row in ready]
    outputs.append(f'(b[{n-1}] and not b[{n-1}])')
    statements.append('return '+' or '.join(outputs))
    return 'def evaluate(b):\n    '+'\n    '.join(statements)+'\n'

def fixtures(witness):
    plain=witness['pairs']
    yield 'plain',256,plain,9400
    yield 'hidden',256,plain+[witness['additional']],9400
    p=random.Random(9401).sample(range(512),512)
    groups=[p[i:i+2] for i in range(0,160,2)]
    yield 'independent',512,groups,9401
    yield 'linked',512,groups+[p[:160:2]],9401
    p=random.Random(9402).sample(range(512),512)
    yield 'overlap',512,[p[:4]+p[i:i+4] for i in range(4,52,4)],9402
    p=random.Random(9403).sample(range(8192),8192)
    yield 'large',8192,[p[:1],p[1:4097]],9403

def concrete(source,n):
    # Only for internally generated test programs.
    scope={'__builtins__':{}}
    exec(compile(source,'<fixture>','exec'),scope)
    evaluate=scope['evaluate']
    def run(indices):
        b=[False]*n
        for i in indices:b[i]=True
        return evaluate(b)
    return run
