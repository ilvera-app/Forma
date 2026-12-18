from pathlib import Path
import sys,time,json,itertools,subprocess,tempfile
from analyze import analyze,usable,z3
from programs import fixtures,generate,concrete
D=Path(__file__).resolve().parent
arch=D.parents[2]
sys.path[:0]=[str(D.parent),str(arch/'memory')]
from search import discover,positions
from store import encode,digest
from checkpoint import Checkpoints
from review import copy_store

def baseline(n,run):
    trace=[]
    def ask(mask):
        value=run(positions(mask))
        trace.append((mask,value))
        return value
    start=time.perf_counter()
    r=discover(n,ask,2048,monotone=True)
    return dict(calls=len(trace),trace=digest(encode(trace)),complete=r['complete'],
                seconds=round(time.perf_counter()-start,5),groups=len(r['causes']))

def flask():
    project=arch/'perception/project'
    rev=subprocess.check_output(['git','-C',project/'upstream','rev-parse','HEAD'],text=True).strip()
    assert rev=='2c1b30d0503cfb064f1cb252e6614a06915a362a'
    data=json.loads(subprocess.check_output([project/'field/env/Scripts/python.exe','-B',D/'flask_check.py']))
    fields=['session.modified','session.permanent',"app.config['SESSION_REFRESH_EACH_REQUEST']"]
    r=analyze(data['source'],fields)
    assert r['complete'],r
    for row,observed in zip(itertools.product([False,True],repeat=3),data['outputs'],strict=True):
        assert any(all(row[i] for i in group) for group in r['groups'])==observed
    r.update(fields=fields,revision=rev,validation=8,outputs=data['outputs'])
    return r,data['source']

def controls():
    cases=dict(external='return external(b[0])',unknown='return other',
        missing='',broken='return (',conditional='return b[0] if b[1] else False',
        baseline='return not b[0]',limit='return b[0]',repair='return b[0] and not b[1]')
    out={}
    for name,line in cases.items():
        src='def evaluate(b):\n    '+line if line else ''
        r=analyze(src,['b[0]','b[1]'],1 if name=='limit' else 4096)
        assert not r['complete'] and r['permission'] is None
        if name=='repair':
            a,b=r['repair']
            run=concrete(src,2)
            assert set(a)<set(b) and run(a) and not run(b)
        out[name]=r
    return out

def main():
    assert __debug__ and digest((D/'protocol.md').read_bytes()).upper()==(D/'frozen.sha256').read_text().strip()
    witness=json.loads((D.parent/'witness.json').read_text())
    rows={}
    sources={}
    for name,n,edges,seed in fixtures(witness):
        src=generate(n,edges,seed)
        sources[name]=src
        run=concrete(src,n)
        domain=[f'b[{i}]' for i in range(n)]
        old=baseline(n,run) if n==256 else None
        if old:assert old['trace']==witness['trace_digest'] and not old['complete']
        r=analyze(src,domain)
        print(name,len(r['groups']),r['calls'],r['seconds'],r['reason'],flush=True)
        assert usable(r,src,domain)
        assert sorted(r['groups'])==sorted(sorted(e) for e in edges)
        t=time.perf_counter()
        count=0
        for group in r['groups']:
            assert run(group)
            count+=1
            for i in range(len(group)):
                assert not run(group[:i]+group[i+1:])
                count+=1
        r.update(inputs=n,validation=count,validation_seconds=round(time.perf_counter()-t,5),baseline=old)
        rows[name]=r
        if name=='hidden':
            assert not usable(rows['plain'],src,domain)
            diff=[g for g in r['groups'] if g not in rows['plain']['groups']]
            assert len(diff)==1 and run(diff[0]) and not concrete(sources['plain'],n)(diff[0])
            r['separating_test']=diff[0]
    rows['flask'],sources['flask']=flask()
    negatives=controls()
    print('Flask',rows['flask']['groups'],'all eight matched. Controls:',len(negatives),flush=True)
    results=dict(cases=rows,controls=negatives,z3=z3.get_version_string(),authority=None)
    with tempfile.TemporaryDirectory() as tmp:
        path=Path(tmp)/'copy'
        copy_store(D.parent/'interaction.sqlite',path)
        m=Checkpoints(path)
        assert m.head()==witness['snapshot']
        h=m.commit(m.head(),'source-scoped interaction findings',{'intent/structure':results,
            'intent/structure-sources':sources})
        m.close()
        m=Checkpoints(path)
        assert m.get(h,'intent/structure')==results and m.get(h,'intent/structure-sources')==sources
        assert m.get(h,'intent/interactions')['unresolved']['trace_digest']==witness['trace_digest']
        m.close()
        copy_store(path,D/'structure.sqlite')
    (D/'results.json').write_text(json.dumps(dict(snapshot=h,**results),indent=2))
    (D/'sources.json').write_bytes(encode(sources))
    print('Restart and historical counterexample passed.')
if __name__=='__main__':main()
