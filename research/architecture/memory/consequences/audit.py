from fixture import *
import statistics
def load(name):return json.loads((D/name).read_text())
obs=load('events.json')
ref=load('reference.json')
assert len(obs)==len(ref)==25
m=Checkpoints(D/'memory.sqlite')
initial=Checkpoints(D.parent/'scale/sample.sqlite')
assert m.interval==128
def check():
    prev={}
    rows=[]
    for i,(r,o) in enumerate(zip(ref,obs,strict=True)):
        assert r['name']==o['name'] and i==o['step']==r['step']
        assert load('first-reference.json')[i]['answers']==r['answers']
        h=o['info']['head']
        keys=m.load(h,full=True)
        assert keys==m.load(h)
        values=r['answers'].copy()
        for label,children in [('editing','ABF'),('writing',['editing','C']),('project',['I','writing'])]:
            values[label]=digest(encode([values[x] for x in children]))
        assert values==o['answers']==load('first-run.json')[i]['answers']
        for k,v in values.items():
            assert m.get(h,'value/'+k)==v
            if k in routes:assert digest(m.bytes(v[1]))==v[1]
        changed={k for k in values if values[k]!=prev.get(k)}
        assert changed==set(o['info']['changed'])
        assert set(r['changed'])==changed.intersection(routes)
        assert set(r['changed'])<=set(o['info']['dirty'])
        assert set(o['info']['groups'])==changed-set(routes)
        prev=values
        if not i:continue
        rows.append(dict(step=i,name=r['name'],dirty=o['info']['dirty'],changed=list(r['changed']),
                         groups=o['info']['groups'],why=o['info']['screen']['reasons'],
                         cost=o['cost'],full=r['cost'],tests=o['info']['screen']['keys'],all=o['info']['screen']['total']))
    assert [r['step'] for r in ref if r['changed']!=r['expected']]==[10,20,24]
    assert all(not rows[i-1]['dirty'] for i in [1,8,21])
    assert m.head()==obs[-1]['info']['head']
    assert m.get(m.head(),'claim/save')==initial.get(initial.head(),'claim/save')
    assert all(m.get(m.head(),k)==initial.get(initial.head(),k) for k in ['request','goal','direction/launch','brand/default'])
    paths=list(m.events(m.head()))
    assert paths[-26][0]==initial.head()
    print('120 page results and 72 group outcomes exact. Prior history, requester and brief intact.')
    print('rechecks',sum(len(row['dirty']) for row in rows),'changed',sum(len(row['changed']) for row in rows),'groups changed',sum(len(row['groups']) for row in rows))
    print('dependency probes',sum(r['tests'] for r in rows),'vs',sum(r['all'] for r in rows))
    print('startup + seed',sum(x['open_ms'] or 0 for x in obs)+obs[0]['cost'],'vs',ref[0]['cost'])
    for k,data in [('selective',obs),('full',ref),('scan',obs),('lookup',obs)]:
        costs=[e[k if k in ('scan','lookup') else 'cost'] for e in data[1:]]
        print(k,'total / median / p95 / max ms',*[round(x,3) for x in (sum(costs),statistics.median(costs),sorted(costs)[22],max(costs))])
    for name,pred in [('local',lambda r:len(r['dirty'])<5),('widespread',lambda r:len(r['dirty'])==5)]:
        subset=list(filter(pred,rows))
        print(name,len(subset),*[round(sum(r[k] for r in subset),1) for k in ('cost','full')])
    print('peak MiB selective and full',*[round(max(v['peak'] for v in x)/2**20,2) for x in [obs,ref]])
    print('before and after memory bytes',initial.db.execute('pragma page_count').fetchone()[0]*4096,(D/'memory.sqlite').stat().st_size)
    dump('timeline.json',rows)
if __name__=='__main__':
    try:check()
    finally:m.close();initial.close()
