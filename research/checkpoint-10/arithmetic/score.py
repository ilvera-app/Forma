from transfer import *
def score():
    assert freeze()==load('freeze.json')
    for f,h in load('seal.json').items():assert sha((D/f).read_bytes())==h
    records=tasks()
    preds={(i,m):p for i,m,p in map(json.loads,(D/'predictions.jsonl').read_text().splitlines())}
    assert len(preds)==len(records)*4
    stats=collections.defaultdict(collections.Counter);group=collections.defaultdict(list);wins=[];loss=[];acquired=[];active=set()
    out=[]
    X={d:grids(d)[3] for d in range(1,5)}
    lib={m:vocab(m) for m in modes}
    for i,(split,repo,url,ln,d,target,sig) in enumerate(records):
        owner=repo.split('/')[0].lower()
        x=X[d]; truth=tuple(outcomes(target,x))
        row=[];evidence={}
        for m in modes:
            choices=preds[i,m];c=stats[m]
            exact=[]
            for rank,e in choices:
                c['matched']+=int(e is not None)
                c['cost']+=rank or budget
                ok=e is not None and None not in truth and predict(e,lib[m],x.tolist())==truth
                exact.append(ok)
                c['false match']+=int(e is not None and not ok)
            solved=all(exact);c['both']+=int(solved)
            row.append(int(solved));evidence[m]=exact
        assert preds[i,'hand']==preds[i,'learned']
        assert row[2]==row[3]
        group[owner].append(row)
        composed=all(e and len(list(walk(e)))>=2 and 'new' in key(e) for j,e in preds[i,'learned'])
        if row[2] and not row[0]:
            wins.append(i)
            if composed:acquired.append(i);active.add(owner)
        if row[0] and not row[2]:loss.append(i)
        out.append([i,owner,row,composed,evidence])
    save('metrics.json',out)
    arr=np.array([np.mean(v,0) for v in group.values()])
    print('tasks owners',len(out),len(group),'score rows',len(out)*512,'blind',blind())
    for j,m in enumerate(modes):
        c=stats[m];print(m,dict(c),'owner rate',round(arr[:,j].mean(),6),'average charged',round(c['cost']/(2*len(out)),1))
        if j<2:
            delta=arr[:,2]-arr[:,j]
            limits=np.quantile(np.random.default_rng(108).choice(delta,(5000,len(delta))).mean(1),[.025,.975])
            print('learned minus',m,np.round([delta.mean(),*limits],6),'owner wins/losses',sum(delta>0),sum(delta<0))
    print('gains and regressions',len(wins),len(loss),'composed gains owners',len(acquired),len(active))
    print('learned newly composed cases',acquired)
    for i in acquired[:4]+loss[:2]:
        print(ascii((i,records[i][1],records[i][5],preds[i,'learned']))[:380])
if __name__=='__main__':score()
