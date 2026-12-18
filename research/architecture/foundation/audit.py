"""Recompute the saved forecast and decision evidence independently of core.evaluate."""
from integration import *
from collections import defaultdict
import itertools
def path(t,x):
    used=[]
    while t[0]=='split':
        used.append(t[1])
        t=dict(t[2]).get(x[t[1]],t[3])
    return tuple(used),t[1]
def main():
    assert __debug__
    assert (D/'protocol.sha256').read_text(encoding='utf-8-sig').strip().lower()==hashlib.sha256((D/'protocol.md').read_bytes()).hexdigest()
    trees=frozen(json.loads((D/'fitted.json').read_text()))
    dev=[json.loads(line) for line in (S/'development.jsonl').read_text().splitlines()]
    train=[(v['fields'],tuple(k for bits,_ in v['branches'] for k in bits)) for v in dev]
    # Stronger diagnostic. Choose the best pair of fixed observations on development only.
    def bycols(cols):
        groups=defaultdict(list)
        for row,y in train:groups[tuple(row[j] for j in cols)].append(y)
        return groups
    def loss(cols):
        return sum(len(rows)*np.var(rows,axis=0).sum() for rows in bycols(cols).values())
    fixed=min(itertools.combinations(range(9),2),key=loss)
    groups=bycols(fixed)
    print('post-protocol control, development best pair',*[FIELDS[j] for j in fixed])
    from world import Sql
    for name,fn in [('original',run),('changed',changed)]:
        data=np.load(D/(name+'.npz'));y=data['observed'];p=data['forecasts'];a=data['choices']
        store=Sql();pred=[];cols=[];ref={}
        w=build(trees[2],train[0][0])
        for i,params in enumerate(schedules(152617,600)):
            e=fn(store,i,params)
            fields=e['fields']
            z=[]
            for _,history in e['branches']:
                authors=[v[0] for v in history]
                count=authors.count('A')
                prior=len(e['before'])+int(params[0]=='late_before')+int(params[-1]=='before')
                written=len(history)>prior and history[prior][0]=='A' and len(history)>prior+int(params[0]=='late_after')+int(params[-1]=='after')
                z.extend([count>0,history[-1][1]==('draft-'+str(i)),count>1,
                          'A' in authors and 'B' in authors and authors.index('B')<len(authors)-1-authors[::-1].index('A'),written])
            assert np.array_equal(z,y[i])
            if i%3:continue
            key=tuple(fields[j] for j in fixed)
            cols.append(np.mean(groups.get(key,[v for _,v in train]),axis=0))
            edit(w,list(enumerate(fields)))
            for k,t in enumerate(trees):
                used,counts=path(t,fields)
                cache=(used,tuple(fields[j] for j in used))
                if cache not in ref:
                    records=[r for x,r in train if all(fields[j]==x[j] for j in used)]
                    assert Counter(records)==dict(counts)
                    ref[cache]=np.mean(records,axis=0)
                assert np.allclose(p[i:i+3,k],ref[cache])
                if k==2:assert w.reads[18][1:]==used
        store.close()
        fixedp=np.repeat(cols,3,axis=0)
        print(name,'fixed Brier',((fixedp-y)**2).mean(),'vs learned',((p[:,2]-y)**2).mean(),'different forecast rows',sum(np.any(fixedp!=p[:,2],axis=1)))
        for j,U in enumerate((protect,tests)):
            truth=y@np.array(U).T
            values=np.take_along_axis(truth,a[:,:,j],axis=1)
            for k in (0,1):
                diff=(values[:,2]-values[:,k]).reshape(-1,3).mean(1)
                print(name,'decision',j,'gain over',k,round(diff.mean(),5),'paired range',np.quantile(np.random.default_rng(411).choice(diff,(5000,len(diff))).mean(1),[.025,.975]))
        print('PASS 1800 direct journal reconstructions and forecast histories')
    print('PASS protocol digest')
if __name__=='__main__':main()
