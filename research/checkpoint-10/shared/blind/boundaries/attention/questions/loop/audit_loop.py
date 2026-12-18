from evaluate import locked
from forecast import *
def main():
    test,logs,p=locked()
    initial=read(ROOT/'memory.json')
    events=read(ROOT/'test-delta.json')
    assert events['parent']==digest(ROOT/'memory.json')
    teach,rand=read(ROOT/'test-teaching.json')
    school,other=read(ROOT/'school-teaching.json')
    for tag,items,controls in [('test',teach,rand),('development',school,other)]:
        print(tag,'originally refuted',len(controls),'targeted and random proof totals',sum(items[i][-1][1]=='proved' for i in controls),sum(t[-1][1]=='proved' for t in controls.values()))
    print('development memory proof count',sum(map(len,initial.values())))
    novel=0;added=0
    for d in range(2,6):
        base=[e for _,e in initial[str(d)]]
        original=World(d,base)
        parent=digest(ROOT/'memory.json')
        current=base.copy()
        for i,e in events['additions'].items():
            if test[int(i)][3]!=d:continue
            assert teach[i][-1][1]=='proved' and teach[i][-1][0]==e
            assert check(d,test[int(i)][4],e)[0]=='proved'
            novel+=int(signature(oracle(e,original.X)) not in original.keys)
            current.append(e);added+=1
        child=World(d,current)
        assert len(child.rules)==len(original.rules)+2*(len(current)-len(base))
        # Restore from the parent, including ordering and derived state.
        restored=World(d,[e for _,e in read(ROOT/'memory.json')[str(d)]])
        assert original.rules==restored.rules and np.array_equal(original.H,restored.H)
        assert digest(ROOT/'memory.json')==parent
        for i,(_,_,_,k,e) in enumerate(test):
            if k!=d:continue
            replay=feedback(restored,e,'loop')
            old=logs['learned-loop'][str(i)]
            assert all(old[f]==replay[f] for f in ['I','y','accept','rule'])
    print('added, new behavior vs previous memory',added,novel,'restored all',len(test),'original question paths and candidates')
    print('test proposals that failed original 24 or final 8 checks',Counter(('none' if e['rule'] is None else 'passed' if e['accept'] else 'initial' if e['first_error']<24 else 'validation') for e in logs['learned-loop'].values()))
    print('full versus original wins/ties/losses')
    Q={d:grids(d)[2] for d in range(2,6)}
    Y=np.array([oracle(e,Q[d]) for _,_,_,d,e in test])
    for name in ['old-archive','old-loop','learned-loop-replay']:
        delta=((p['learned-loop']-Y)**2).mean(1)-((p[name]-Y)**2).mean(1)
        print(name,sum(delta<0),sum(delta==0),sum(delta>0))
if __name__=='__main__':
    with threadpool_limits(limits=1):main()

