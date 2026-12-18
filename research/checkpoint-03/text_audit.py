"""Additional audit prompted by wrappers in the results. No test cases used to fit."""
from text_test import *
def template(x,y):
    # Most frequent outer affix pair, using first occurrence of input in each output.
    counts=collections.Counter()
    for a,b in zip(x,y):
        if not a:continue
        pos=b.find(a)
        if pos!=-1:counts[b[:pos],b[pos+len(a):]]+=1
    (pre,suf),n=counts.most_common(1)[0] if counts else (('',''),0)
    return lambda v:pre+v+suf
def run():
    x,rows=load()
    stats=collections.defaultdict(collections.Counter)
    signatures=collections.Counter(); examples=[]
    for r in rows:
        y=r['y'];f=learn(x[:32],y[:32]);w=template(x[:32],y[:32])
        wrapper=all(w(a)==b for a,b in zip(x[:32],y[:32]))
        keys=['all','fits_wrapper' if wrapper else 'other']
        accept=all(f(x[j])==y[j] for j in range(32,48))
        known=set(y[:32])
        trials=range(48,176)
        ok=[f(x[j])==y[j] and y[j]!=None for j in trials]
        raw=[w(x[j])==y[j] and y[j]!=None for j in trials]
        novel=[y[j] is not None and x[j]!=y[j] and y[j] not in known for j in trials]
        rejected=sum(y[j] is None for j in trials)
        for k in keys:
            stats[k].update(dict(functions=1,unsupported=rejected,hits=sum(ok),wrapper_hits=sum(raw),
                                 complete=int(all(ok)),wrapper_complete=int(all(raw)),novel=sum(novel),
                                 novel_hit=sum(a and b for a,b in zip(ok,novel)),novel_wrapper=sum(a and b for a,b in zip(raw,novel))))
        if all(ok):
            signatures[tuple(y[48:176])]+=1
            if not all(raw) and len(examples)<6:examples.append((r['pkg'],r['name'],x[49],y[49]))
    for k,c in stats.items():print(k,dict(c))
    print('distinct perfect test signatures',len(signatures),'of',sum(signatures.values()))
    print('example non-wrapper wins',ascii(examples))
if __name__=='__main__':run()
