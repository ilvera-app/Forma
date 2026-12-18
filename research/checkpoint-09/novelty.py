"""Oracle-only audit. Can a single pre-generated candidate reproduce these results?"""
from harness import *
from policy import library
def sig(row):
    x=np.packbits(row).tobytes()
    return min(x,bytes(b^255 for b in x))
def main():
    manifest=json.loads((D/'manifest.json').read_text())
    t=list(rows('templates.jsonl'))
    cert=json.loads((D/'certification.json').read_text())
    assert freeze()==json.loads((D/'freeze.json').read_text())
    seen=collections.defaultdict(set)
    for d in range(2,7):
        a,b,x=inputs(d);engine=Engine(a,x)
        goals=collections.defaultdict(set)
        for i,k,g,h in manifest:
            if k==d:goals[sig(oracle(t[i][-1],x))].add(i)
        for key in ['old','bigfixed','bigblind']:
            def update(h):
                # Include either orientation for every literal and conjunction.
                for row in np.packbits(h,axis=1):
                    for z in [row.tobytes(),(~row).tobytes()]:
                        if z in goals:seen[key].update(goals[z])
            if key=='old':
                update(library(x).astype(bool));continue
            update(engine.at)
            for stage in ([0] if key=='bigfixed' else [1,2,3,4]):
                for _,_,ids,mask in engine.constant(key,stage):
                    for start in range(0,len(ids),512):
                        ix=ids[start:start+512];m=mask[start:start+512]
                        v=engine.at[ix[:,0]].copy()
                        for j in range(1,ix.shape[1]):
                            v^=((m>>j)&1).astype(bool)[:,None]
                            v&=engine.at[ix[:,j]]
                        update(v)
    for key in ['old','bigfixed','bigblind']:
        print('has exact member',key,len(seen[key]))
    for k in methods[1:]:
        c=collections.Counter(i for i,r,a,s,status,w in cert if a==k and status=='proved')
        full={i for i,x in c.items() if x==2}
        print(k,'both proved',len(full),'outside old',len(full-seen['old']),'outside fixed',len(full-seen['bigfixed']),'outside all three',sorted(full-set.union(*seen.values())))
        if k in ('bigfixed','bigblind'):assert not full-seen[k]
if __name__=='__main__':main()
