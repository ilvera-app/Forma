"""Observe a completed Jinja source return in an isolated replay, separate from open events."""
from pathlib import Path
import sys,tempfile,sqlite3,time,contextlib
from unittest.mock import patch
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'runtime'))
from observe_world import cases,prepare,observe,materials,CASES,SOURCES,driver,INDEX
from ancestry import M,R,duplicate,check_lineage,sha,read,save,stamp,ensure,digest
from importlib.metadata import version
from jinja2 import FileSystemLoader,TemplateNotFound
import jinja2.loaders

def measure(db,view):
    originals=driver.resources(db)
    events=[]
    before=FileSystemLoader.get_source
    def inspect(self,environment,template):
        key=driver.TEMPLATE+template
        try:result=before(self,environment,template)
        except TemplateNotFound:
            events.append(dict(key=key,returned=False,input=None,text=None))
            raise
        text,full,_=result
        ensure(Path(full).as_posix().endswith('/'+key),'unbound loader path')
        sample=originals[key]
        prior=sample.decode(self.encoding)
        ensure(text==prior.replace('\r\n','\n').replace('\r','\n'),'source content mismatch')
        ensure(view['inputs'][key]==digest(sample),'source version mismatch')
        events.append(dict(key=key,returned=True,input=digest(sample),text=digest(text.encode())))
        return result
    with patch.object(FileSystemLoader,'get_source',inspect):
        seen,ms=observe(db,'I',False)
    ensure(not seen['reads']and not seen['unsupported'],'capture should be disabled')
    ensure(materials(db)==view,'render changed managed inputs')
    ensure(any(v['returned']and v['key']==INDEX for v in events),'missing index')
    return seen,events,ms

def main():
    check_lineage()
    config=dict(implementation=sha(ROOT/'loader_return.py'),lineage=sha(R/'lineage.json'),
                source=sha(R/'proposals.json'),observer=sha(R/'observe_world.py'),
                contract=sha(ROOT/'open.md'),library=sha(Path(jinja2.loaders.__file__)),versions={k:version(k) for k in ('jinja2','flask')})
    save(ROOT/'observation-lock.json',config)
    index=read(R/'proposals.json')
    receipts={};cost=[]
    for name,edits in cases():
        key=SOURCES/(name+'.json')
        ensure(sha(key)==index['files'][name],'unrecognized scenario')
        original=read(key)
        with tempfile.TemporaryDirectory(prefix='returns-')as tmp:
            file=Path(tmp)/'copy.sqlite'
            duplicate(M/'consequences/app.sqlite',file)
            with contextlib.closing(sqlite3.connect(file))as db:
                state=prepare(db,file,edits)
                ensure(state==original['state'],'scenario mismatch')
                trial,events,t=measure(db,state)
        ensure(all(trial[k]==original['trace'][k] for k in ('path','fingerprint','status','body')),'divergent rendering')
        scope=dict(revision=state['revision'],generation=state['generation'],origin=original['source'],
                   route=trial['path'],case=name,output=trial['fingerprint'],reader=config['library'])
        rec=dict(scope=scope,coverage=state['catalog'],closed=True,events=events)
        receipts[name]=rec;cost.append(t)
    ensure(list(receipts)==CASES,'missing trial')
    path=ROOT/'raw'/'returns.json'
    save(path,receipts)
    save(ROOT/'returns.json',dict(program=sha(ROOT/'observation-lock.json'),file=sha(path),scope={k:stamp(v) for k,v in receipts.items()}))
    check_lineage()
    if not (ROOT/'loader-cost.json').exists():save(ROOT/'loader-cost.json',cost)
    print('renders',len(receipts),'milliseconds',round(sum(cost),3),'returned',sum(v['returned'] for r in receipts.values() for v in r['events']))
if __name__=='__main__':
    assert __debug__
    main()
