from forecast import *
def locked():
    checkseal()
    for f,h in read(ROOT/'locked.json').items():assert digest(ROOT/f)==h
    return read(ROOT/'test.json'),read(ROOT/'logs.json'),np.load(ROOT/'predictions.npz')
def main():
    test,logs,p=locked();timing=read(ROOT/'timing.json')
    grids0={d:grids(d) for d in range(2,6)}
    Y=np.array([oracle(e,grids0[d][2]) for _,_,_,d,e in test])
    for name,items in logs.items():
        for i,event in items.items():
            pkg,_,_,d,e=test[int(i)]
            X=grids0[d][1][event['I']]
            assert len(np.unique(X,axis=0))==32
            assert np.array_equal(oracle(e,X),event['y'])
            if event['accept']:assert np.array_equal(oracle(event['rule'],X),event['y'])
    print('replay passed',len(Y),len(logs))
    costs={}
    for name in ['old-archive','old-loop','learned-archive','matched-loop','first-loop','raw-loop','learned-random','learned-always','learned-loop-replay','learned-loop']:
        s=p[name];loss=((s-Y)**2).mean(1);wrong=((s>.5)!=Y).mean(1);costs[name]=loss
        ev=logs[name.replace('-replay','')]
        print(name,'loss %.6f error %.5f perfect %d surprise %d accepted %d seconds %.3f'%(loss.mean(),wrong.mean(),sum(wrong==0),sum(v['surprise'] for v in ev.values()),sum(v['accept'] for v in ev.values()),timing.get(name,0)))
    sources=np.array([t[0] for t in test])
    def interval(x):
        return np.quantile(np.random.default_rng(952).choice(x,(5000,len(x))).mean(1),[.025,.975]).round(6)
    for name,c in costs.items():
        if name=='learned-loop':continue
        diff=costs['learned-loop']-c
        grouped=np.array([diff[sources==s].mean() for s in np.unique(sources)])
        print('full minus',name,round(diff.mean(),6),interval(diff),'source avg',round(grouped.mean(),6),interval(grouped))
    for pkg in np.unique(sources):
        j=sources==pkg
        print(pkg,int(sum(j)),*[round(float(costs[k][j].mean()),5) for k in ('old-archive','old-loop','learned-loop')])
if __name__=='__main__':main()
