"""Read-only follow-up on frozen forecasts. No proposal or refit."""
from bench import *
from run import names
def contrast(tab):
    for hard in [False,True]:
        by=collections.defaultdict(list)
        for i,d,g,h in json.loads((D/'manifest.json').read_text()):
            if hard and not h:continue
            def avg(m,n,k=0):return np.mean([tab[i,r,n][m][k] for r in [0,1]])
            by[g].append([avg('uncertain',16),avg('random',16),avg('space',16),avg('cover',16),avg('impact',16),avg('random',32),avg('uncertain',32),avg('uncertain',32,1),avg('random',32,1)])
        a=np.array([np.mean(v,0) for v in by.values()])
        print('hard',hard,'summary',np.round(a.mean(0),7))
        for j in range(1,6):
            z=a[:,0]-a[:,j];rng=np.random.default_rng(180)
            lo,hi=np.quantile(rng.choice(z,(5000,len(z))).mean(1),[.025,.975])
            print('relative reduction, delta, interval, owners better/worse',j,round(1-a[:,0].mean()/a[:,j].mean(),5),np.round([z.mean(),lo,hi],6),sum(z< -1e-8),sum(z>1e-8))
def main():
    tab={(i,r,n):z for i,r,n,z in rows('results.jsonl')};contrast(tab)
    t=list(rows('templates.jsonl'));inputs={d:grids(d) for d in range(2,7)}
    y={i:oracle(t[i][-1],inputs[d][3]) for i,d,g,h in json.loads((D/'manifest.json').read_text())}
    stats=collections.defaultdict(collections.Counter)
    with (D/'predictions.bin').open('rb') as f:
        for i,r,m,seq in rows('transcripts.jsonl'):
            for model in ([m,'trees'] if m=='random' else [m]):
                for n in (8,16,32):
                    p=np.frombuffer(f.read(2048),dtype='<f4')
                    err=(p>=.5)!=y[i];sure=(p>=.95)|(p<=.05)
                    assert np.isclose(1-err.mean(),tab[i,r,n][model][1])
                    if model=='uncertain':
                        c=stats[n];c.update(total=len(p),errors=int(err.sum()),confident=int(sure.sum()),wrong=int((err&sure).sum()),perfect=int(not err.any()))
    print(stats)
    for n,c in stats.items():print(n,'error if confident',round(c['wrong']/c['confident'],5))
if __name__=='__main__':main()
