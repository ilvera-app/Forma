from score import *
from collections import defaultdict
def main():
    cases=json.loads((P/'all.json').read_text())
    log=json.loads((P/'queries.json').read_text())
    R=np.load(P/'scores.npy')
    for d in range(2,6):
        X,orig,H,_=tasks(d)
        selected=[i for i,c in enumerate(cases) if c[3]==d]
        Q=pairs(d)
        results={i:oracle(cases[i][-1],Q[:256]) for i in selected}
        groups=defaultdict(list)
        for i in selected:
            hist=log[str(i)]['synth']
            assert len(hist)==len({a for a,y in hist})==8
            np.testing.assert_array_equal([y for a,y in hist],oracle(cases[i][-1],X[[a for a,y in hist]]))
            groups[tuple(y for a,y in hist)].append(i)
        print(d,'unique paths',len(groups),'shared by',sum(len(g) for g in groups.values() if len(g)>1))
        worst=(-1,None)
        for g in groups.values():
            for j,i in enumerate(g):
                for h in g[:j]:
                    diff=int(sum(results[i]!=results[h]))
                    if diff>worst[0]:worst=diff,(i,h)
        print('same answers, most disagreements',worst)
        if worst[1] and d==3:
            for i in worst[1]:print(i,cases[i],log[str(i)]['synth'])
        # Tests with genuinely new splits, with an ordinary parent and mutation.
        for i in selected:
            done=False
            for j,bit in log[str(i)]['synth']:
                if j<768:continue
                dist=(H[:,:768]!=H[:,j,None]).sum(0)
                if dist.min()==0 or dist.max()==len(H):continue
                print('new input',X[orig[j-768]],'to',X[j],'case',i,'observed',bit,'errors',R[i,:,1,0].round(4))
                done=True;break
            if done:break
if __name__=='__main__':main()
