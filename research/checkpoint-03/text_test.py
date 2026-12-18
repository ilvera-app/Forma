"""Learn local character/gap emissions per caller, only from the first 32 pairs."""
from archive import D,run,json,collections,time
from difflib import SequenceMatcher
from functools import lru_cache
import random,statistics
@lru_cache(maxsize=50000)
def alignment(x,y):
    # Even positions are gaps. Odd positions are input characters.
    a=['']*(2*len(x)+1)
    for op,i,j,k,l in SequenceMatcher(None,x,y,autojunk=False).get_opcodes():
        n=min(j-i,l-k)
        for t in range(n):a[2*(i+t)+1]=y[k+t]
        if k+n<l:a[2*j]=y[k+n:l]
    assert ''.join(a)==y
    return a
def keys(x):
    for i in range(len(x)+1):
        left=x[i-1] if i>0 else None
        right=x[i] if i<len(x) else None
        yield ('gap',left is None,right is None),left,right,''
        if right is not None:yield ('char',right),left,(x[i+1] if i+1<len(x) else None),right
def learn(xs,ys,context=True):
    counts=collections.defaultdict(collections.Counter)
    def contexts(c,l,r):
        yield (c,)
        if context:
            yield (c,l is None,r is None)
            yield (c,l,r)
    for x,y in zip(xs,ys):
        for (c,l,r,_),emit in zip(keys(x),alignment(x,y)):
            for key in contexts(c,l,r):counts[key][emit]+=1
    table={k:v.most_common(1)[0][0] for k,v in counts.items() if len(k)==1 or sum(v.values())>=2}
    def apply(x):
        if x is None:return None
        out=[]
        for c,l,r,v in keys(x):
            for key in contexts(c,l,r):v=table.get(key,v)
            out.append(v)
        return ''.join(out)
    return apply
@lru_cache(maxsize=100000)
def closest(xs,x):
    return max(range(len(xs)),key=lambda i:SequenceMatcher(None,xs[i],x,autojunk=False).ratio())
def nearest(xs,ys,x):return None if x is None else ys[closest(xs,x)]
def load():
    data=json.loads((D/'strings.json').read_text())
    return data['x'],data['rows']
def main():
    x,rows=load()
    print('functions and packages',len(rows),len({r['pkg'] for r in rows}))
    train=tuple(x[:32])
    stats=collections.defaultdict(collections.Counter)
    family=collections.defaultdict(lambda:collections.defaultdict(list))
    examples=collections.defaultdict(list)
    rng=random.Random(44)
    tick=time.monotonic()
    for r in rows:
        y=r['y'];known=y[:32];pool=set(known)
        mode=collections.Counter(known).most_common(1)[0][0]
        methods={'copy':lambda s:s,'mode':lambda s:mode,'nearest':lambda s:nearest(train,known,s),
                 'simple':learn(train,known,False),'context':learn(train,known),
                 'shuffled':learn(train,rng.sample(known,len(known)))}
        for name,f in methods.items():
            c=stats[name]
            accept=all(f(x[j])==y[j] for j in range(32,48))
            right=novel=hit=0
            for j in range(48,176):
                guess=f(x[j]); ok=y[j] is not None and guess==y[j]
                right+=int(ok)
                if y[j]!=x[j] and y[j] not in pool:
                    novel+=1;hit+=int(ok)
                if name=='context' and accept and not ok and len(examples['failed'])<4:
                    examples['failed'].append((r['pkg'],r['name'],j,x[j][:40],guess[:40],str(y[j])[:40]))
            family[name][r['pkg']].append(right/128)
            c.update(dict(right=right,total=128,novel=novel,novel_hit=hit,all=int(right==128),accepted=int(accept),survived=int(accept and right==128)))
            if name=='context' and right==128 and hit>10 and len(examples['success'])<4:examples['success'].append((r['pkg'],r['name'],hit))
    for k,c in stats.items():
        print(k,dict(c),'accuracy %.5f package %.5f novel %.5f'%(c['right']/c['total'],statistics.mean(statistics.mean(v) for v in family[k].values()),c['novel_hit']/c['novel']))
    print(ascii(dict(examples)))
    print('sec',time.monotonic()-tick)
if __name__=='__main__':main()
