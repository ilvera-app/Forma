"""Retrospective diagnostic. Use multiple outputs per call only to measure a shared edit location."""
from evaluate import *
def detect(x,pairs):
    # All fields are tagged strings. Require two different supported substitutions.
    if len(pairs)<2 or any(not v.startswith('s') or y is None or not y.startswith('s') for v,y in pairs):return set()
    a=x[1:];v,y=pairs[0]
    width=len(a)+len(v)-len(y)
    if not 0<=width<=len(a):return set()
    return {(i,width) for i in range(len(a)-width+1)
            if all(a[:i]+v[1:]+a[i+width:]==y[1:] for v,y in pairs)}
def main():
    rows=read()
    repeat={(r['id'],r['site']):r for r in map(json.loads,(D/'repeat.jsonl').read_text().splitlines())}
    stats=collections.Counter()
    for r in rows:
        tr,_=split(r)
        if not(witness(tr,0) and witness(tr,1)):continue
        obs=collections.defaultdict(list)
        for x,v,y in tr:obs[x].append((v,y))
        labels=[next(iter(p)) for x,pairs in obs.items() if len(p:=detect(x,pairs))==1]
        if len(labels)<4:continue
        stats['training sites']+=1
        q=repeat.get((r['id'],r['site']))
        if not q:continue
        fixed=collections.Counter(labels).most_common(1)[0][0]
        right=collections.Counter((len(x)-1-i-w,w) for x,pairs in obs.items() for i,w in detect(x,pairs)).most_common(1)[0][0]
        vp={v for x,v,y in tr}
        c=collections.Counter();positions=set();ends=set()
        for call in q['calls']:
            x=call['ctx'][0]
            pairs=[(v,y) for v,y in zip(q['pool'],call['ys']) if v not in vp]
            if x in obs or len(pairs)<2:continue
            c['calls']+=1
            pos=detect(x,pairs)
            if len(pos)!=1:continue
            i,w=next(iter(pos));end=len(x)-1-i-w
            positions.add(i);ends.add(end)
            c['whole input']+=int(i==0 and end==0)
            c['unique']+=1;c['fixed left']+=int((i,w)==fixed);c['fixed right']+=int((end,w)==right)
        if c['calls']:
            print(r['name'],r['id'],r['site'],len(labels),fixed,right,len(positions),len(ends),dict(c))
            stats.update(c);stats['evaluated']+=1;stats['both move']+=int(len(positions)>1 and len(ends)>1)
    print(stats)
if __name__=='__main__':main()

