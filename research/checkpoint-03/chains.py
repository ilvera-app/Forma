"""Paired string chains. Matching a final answer does not imply a correct intermediate."""
from text_test import *
from text_audit import template
def main(audit=False):
    x,rows=load()
    clean=[r for r in rows if r['clean']]
    check=run(clean,'strings',x[:48])
    passed=[r for r in clean if r['id'] in check and check[r['id']]==r['y'][:48] and None not in check[r['id']]]
    print('clean checked and accepted',len(clean),len(passed))
    random.Random(778).shuffle(passed)
    # Choose the first cyclic shift with minimal same-package pairs. No test outputs used.
    n=len(passed)
    best=min(range(1,n),key=lambda j:sum(r['pkg']==passed[(i+j)%n]['pkg'] for i,r in enumerate(passed)))
    pairs=[(r,passed[(i+best)%n]) for i,r in enumerate(passed) if r['pkg']!=passed[(i+best)%n]['pkg']]
    print('selected',len(pairs),'pairs',len(set((r['pkg'],s['pkg']) for r,s in pairs)),'package pairs')
    xx=x[48:80]; train=tuple(x[:32])
    mids=run([r for r,_ in pairs],'strings',xx)
    targets=run([dict(s,inputs=mids.get(r['id'],[None]*32)) for r,s in pairs],'strings')
    stats=collections.defaultdict(collections.Counter)
    mismatches=unsupported=0
    examples={}
    for r,s in pairs:
        m=mids.get(r['id'],[None]*32);y=targets.get(s['id'],[None]*32)
        ok=[v is not None and w is not None and v==r['y'][48+j] for j,(v,w) in enumerate(zip(m,y))]
        mismatches+=sum(v!=r['y'][48+j] for j,v in enumerate(m))
        unsupported+=sum(not t for t in ok)
        def models(u):
            if audit:
                return {'template':template(train,u['y'][:32]),'context':learn(train,u['y'][:32])}
            return {'copy':lambda a:a,'nearest':lambda a:nearest(train,u['y'][:32],a),
                    'simple':learn(train,u['y'][:32],False),'context':learn(train,u['y'][:32])}
        f,g=models(r),models(s)
        wrappers=sum(all(model['template'](a)==b for a,b in zip(train,row['y'][:32])) for model,row in [(f,r),(g,s)]) if audit else 0
        for key in f:
            c=stats[(key,wrappers) if audit else key];all_ok=True
            for j,a in enumerate(xx):
                b=f[key](a);z=g[key](b)
                first=m[j] is not None and b==m[j] and m[j]==r['y'][48+j]
                final=ok[j] and z==y[j]
                oracle=ok[j] and g[key](m[j])==y[j]
                hard=ok[j] and a!=m[j] and m[j]!=y[j] and y[j]!=a
                unseen=hard and m[j] not in train and m[j] not in r['y'][:32] and y[j] not in s['y'][:32]
                c.update(dict(total=1,first=int(first),second_given_true=int(oracle),final=int(final),masked=int(final and not first),
                        both=int(first and final),hard=int(hard),hard_both=int(hard and first and final),hard_final=int(hard and final),
                        unseen=int(unseen),unseen_both=int(unseen and first and final)))
                all_ok &= first and final
                if key=='context' and unseen:
                    case='masked' if final and not first else 'both' if first and final else 'wrong'
                    if case not in examples:examples[case]=(r['pkg'],r['name'],s['pkg'],s['name'],a,m[j],b,y[j],z)
            c['whole']+=int(all_ok)
    print('first vs stored mismatches incl unsupported',mismatches,'ineligible rows counted as misses',unsupported)
    for k,c in stats.items():print(k,dict(c))
    print(ascii(examples))
if __name__=='__main__':
    import sys
    main('--audit' in sys.argv)
