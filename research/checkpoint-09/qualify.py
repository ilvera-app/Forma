from harness import *
def main():
    assert freeze()==json.loads((D/'freeze.json').read_text())
    seal=json.loads((D/'seal.json').read_text());assert hashes(seal)==seal
    manifest=json.loads((D/'manifest.json').read_text())
    t=list(rows('templates.jsonl'));X={d:inputs(d) for d in range(2,7)}
    y={i:oracle(t[i][-1],X[d][2]) for i,d,g,h in manifest}
    print('repositories',len({t[i][0] for i,d,g,h in manifest}),'score cases',len(y)*512)
    data={};cost=collections.defaultdict(list);audit=collections.defaultdict(collections.Counter)
    with (D/'forecasts.bin').open('rb') as f:
        for i,r,m,seq,num,elapsed,s in rows('../checkpoint-09/records.jsonl'):
            d=t[i][3];idx,z=np.array(seq).T
            assert np.array_equal(oracle(t[i][-1],X[d][r][idx]),z) and len(set(idx))==32
            cost[m].append((num,elapsed))
            for n,expr in zip((16,32),s):
                p=np.frombuffer(f.read(2048),dtype='<f4').astype(float)
                assert len(p)==512 and (p>=0).all() and (p<=1).all()
                err=(p>=.5)!=y[i];certain=(p<=.05)|(p>=.95)
                data[i,r,m,n]=[float(np.mean((p-y[i])**2)),float(1-err.mean()),int(not err.any())]
                if n==32:audit[m].update(total=512,conf=int(certain.sum()),wrong=int((certain&err).sum()),table=int('op' in expr))
        assert not f.read(1) and len(data)==len(y)*len(methods)*4
    (D/'metrics.jsonl').write_text(''.join(json.dumps([*k,*v])+'\n' for k,v in data.items()))
    for m in methods:
        v=audit[m];print('cost',m,'proposals milliseconds',np.mean(cost[m],0)*[1,1000],'coverage wrong tables',round(v['conf']/v['total'],5),round(v['wrong']/max(v['conf'],1),5),v['table'])
    for hard in [False,True]:
        selected=[(i,g) for i,d,g,h in manifest if not hard or h]
        for n in (16,32):
            print('balanced' if hard else 'all',n,len(selected),'owners',len({g for i,g in selected}))
            by=collections.defaultdict(list);perfect=collections.defaultdict(set)
            for i,g in selected:
                pair=np.array([[data[i,r,m,n] for m in methods] for r in range(2)])
                by[g].append(pair.mean(0))
                for j,m in enumerate(methods):
                    if pair[:,j,2].min():perfect[m].add(i)
            vals=np.array([np.mean(v,0) for v in by.values()])
            for j,m in enumerate(methods):
                print(m,*np.round(vals.mean(0)[j,:2],6),'perfect',len(perfect[m]))
                if m=='fuse' or n!=32:continue
                delta=vals[:,4,0]-vals[:,j,0]
                rng=np.random.default_rng(9001)
                ci=np.quantile(rng.choice(delta,(5000,len(delta))).mean(1),[.025,.975])
                print('fuse minus',m,np.round([delta.mean(),*ci],6),'owner wins/losses',sum(delta< -1e-8),sum(delta>1e-8),'exact gains/losses',len(perfect['fuse']-perfect[m]),len(perfect[m]-perfect['fuse']))
if __name__=='__main__':main()
