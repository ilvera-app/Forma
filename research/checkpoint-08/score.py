from bench import *
from run import commit,names
def main():
    assert commit()==json.loads((D/'freeze.json').read_text())
    for p,digest in json.loads((D/'sealed.json').read_text()).items():assert sha((D/p).read_bytes())==digest
    manifest={i:(d,g,h) for i,d,g,h in json.loads((D/'manifest.json').read_text())}
    templates=list(rows('templates.jsonl'))
    grid={d:grids(d) for d in range(2,7)}
    y={i:oracle(templates[i][-1],grid[d][-1]) for i,(d,g,h) in manifest.items()}
    tab={};seen=set()
    with (D/'predictions.bin').open('rb') as f:
        for i,r,m,seq in rows('transcripts.jsonl'):
            d,g,h=manifest[i]
            assert (i,r,m) not in seen;seen.add((i,r,m))
            idx,z=np.array(seq).T
            assert len(set(idx))==32 and list(idx[:2])==[0,1]
            assert np.array_equal(z,oracle(templates[i][-1],grid[d][1+r][idx]))
            for model in ([m,'trees'] if m=='random' else [m]):
                for n in (8,16,32):
                    p=np.frombuffer(f.read(2048),dtype='<f4').astype(float)
                    assert len(p)==512 and np.all((0<=p)&(p<=1))
                    hit=((p>=.5)==y[i])
                    tab.setdefault((i,r,n),{})[model]=[float(np.mean((p-y[i])**2)),float(hit.mean()),int(hit.all())]
        assert f.read()==b'' and len(seen)==len(manifest)*10
    (D/'results.jsonl').write_text(''.join(json.dumps([i,r,n,z])+'\n' for (i,r,n),z in tab.items()))
    for hard in [False,True]:
        for r in (0,1):
            for n in (8,16,32):
                data=collections.defaultdict(list);perfect=collections.Counter()
                for i,(d,g,h) in manifest.items():
                    if hard and not h:continue
                    record=tab[i,r,n]
                    data[g].append([record[m][:2] for m in names+['trees']])
                    for m,v in record.items():perfect[m]+=v[2]
                arr=np.array([np.mean(t,axis=0) for t in data.values()])
                print('hard' if hard else 'all','repeat',r,n,'owners',len(arr))
                for j,m in enumerate(names+['trees']):
                    print(m,*np.round(arr[:,j].mean(0),6),'perfect',perfect[m])
                    if n==16 and m!='impact':
                        delta=arr[:,4,0]-arr[:,j,0]
                        rng=np.random.default_rng(814)
                        bs=np.concatenate([rng.choice(delta,(250,len(delta))).mean(1) for _ in range(20)])
                        print('impact minus',m,np.round([delta.mean(),*np.quantile(bs,[.025,.975])],6),'better/worse',sum(delta< -1e-8),sum(delta>1e-8))
if __name__=='__main__':main()
