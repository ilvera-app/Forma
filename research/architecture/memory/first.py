"""Replay a Chapter 2 request through a real process boundary. No live authority."""
from store import *
import bridge,subprocess,sys,os,time,tempfile,statistics,shutil,re
D=Path(__file__).resolve().parent
assert __debug__ and digest((D/'first-build.md').read_bytes()).upper()==(D/'first-build.sha256').read_text().strip()
def handoff():return json.loads((bridge.A/'handoff.json').read_text())
def event(n):return handoff()['events'][n-1]['evidence']
def save(p,x):p.write_bytes(json.dumps(x,indent=2).encode())
def req():
    e=event(8)
    f=e['form']
    return [e['account'],e['post'],e['request_id'],digest(json.dumps([int(f['revision']),f['title'],f['body']]).encode()),int(f['revision'])+1]
from receipt import roles, observed

def ingest(m,n):
    e=event(n)
    updates={'audit/'+str(n):e,'cursor':n}
    if n==8:
        updates['claim/save']=dict(question='Was my submission saved?',requires=roles,identity=req(),
            reason='A receipt must establish the owner even when two users have the same request ID.')
    if 'latest' in e:updates['last observed revision']=e['latest'][0]
    if 'span' in e:
        claim=m.get(m.head(),'claim/save')
        updates.update(observed(e,claim['identity']))
        updates['reader']=dict(file=e['file'],hash=e['hash'],source=e['source'],span=e['span'])
    if e['stage']=='rollback':
        for r in roles:updates['evidence/'+r]=dict(state='retired',artifacts=[])
    return m.commit(m.head(),f'audit {n}',updates)

def boot(file):
    artifacts={}
    linked=bridge.build(artifacts)
    h=handoff()
    for k,b in artifacts.items():assert digest(b)==k
    m=Memory(file,True)
    m.commit(None,'pin archive and request',{'request':h['request'],'goal':h['interpretation'],'project':linked['commit'],
        'manifest':event(1)['manifest'],'candidate':event(2)['manifest']},blobs=artifacts.values())
    for i in range(1,16):ingest(m,i)
    assert m.inspect(m.head(),'save')['conditions']['requester']=='unknown'
    m.commit(m.head(),'supplied design scenario',{
        'brand/default':'restrained typography and palette',
        'direction/launch':'expressive collage for this launch only',
        'direction/docs':'follow the brand default',
        'forma/style':'minimal layouts',
        'user/global style':None,
        'review/launch':dict(judgment='excellent',basis='Clear hierarchy, readable type, deliberate rhythm',origin='supplied fixture'),
        'recommendation/launch':'quiet opening',
        'measured/launch':None,
        'question/launch':dict(trigger='visitors may miss the call to action',tried=['static review'],
        alternatives=['visual competition','unclear wording'],next='test first-click accuracy',stop='brief changed or budget unavailable')})
    print('writer stopped after account evidence disappeared',flush=True)
    m.close()

def interrupt(file):
    m=Memory(file)
    # Force process exit after writing a new head, before transaction commit.
    @contextmanager
    def crash():
        m.db.execute('begin immediate')
        yield
        os._exit(47)
    m.transaction=crash
    m.commit(m.head(),'interrupted override',{'direction/launch':'invalid','evidence/requester':{'state':'retired','artifacts':[]}})

def resume(file):
    m=Memory(file)
    before=m.head()
    expected=m.get(before,'claim/save')
    assert m.get(before,'cursor')==15 and expected['requires']==roles and expected['identity']==req()
    assert m.get(before,'last observed revision')==8 and expected['identity'][-1]==7
    assert m.get(before,'request')==handoff()['request']
    assert m.inspect(before,'save')['conditions']['requester']=='unknown'
    assert not m.inspect(before,'save')['eligible']
    assert m.get(before,'direction/launch')=='expressive collage for this launch only'
    assert m.get(before,'question/launch')['next']=='test first-click accuracy'
    m.fork('imagination',before)
    conjecture={'assumption':'The missing account check holds','parent':before}
    binding={'state':'supported','artifacts':[digest(encode(conjecture))],'origin':'imagined'}
    imagined=m.commit(before,'imagine a valid account binding',{'evidence/requester':binding},branch='imagination',blobs=[encode(conjecture)])
    preview=m.inspect(imagined,'save')
    assert preview['supported'] and not preview['eligible'] and preview['permission'] is None
    assert m.head()==before and not m.inspect(before,'save')['eligible']
    for modification in [{'claim/save':dict(expected,requires=roles[1:])},{'evidence/requester':binding}]:
        try:m.commit(before,'invalid shortcut',modification)
        except Conflict:pass
        else:raise AssertionError
    assert m.head()==before
    print('rejected dropped actor requirement and copied hypothetical evidence')
    fresh=m.commit(before,'change the brief',{'direction/launch':'cinematic full-bleed photography','question/launch':{'status':'retired','reason':'brief changed'}})
    cleared=m.commit(fresh,'clear active style',{'forma/style':None})
    for k in ['review/launch','brand/default','recommendation/launch','direction/docs','user/global style','measured/launch','claim/save']:
        assert m.get(cleared,k)==m.get(before,k)
    assert m.get(cleared,'direction/launch')==m.get(fresh,'direction/launch')
    assert m.get(cleared,'forma/style') is None and m.get(cleared,'review/launch')['judgment']=='excellent'
    assert m.get(cleared,'user/global style') is None and m.get(cleared,'measured/launch') is None
    assert m.get(before,'forma/style')=='minimal layouts'
    try:m.commit(before,'outdated writer',{'direction/launch':'obsolete'})
    except Conflict:pass
    else:raise AssertionError
    for i in range(16,34):ingest(m,i)
    assert not m.inspect(m.head(),'save')['eligible']
    assert m.get(m.head(),'direction/launch')==m.get(fresh,'direction/launch')
    print('restart, interrupted transaction, isolation, conflicting writer, scoped brief and preference reset passed')
    m.close()
def audit(file):
    start=time.perf_counter_ns()
    m=Memory(file)
    cold=time.perf_counter_ns()-start
    head=m.head()
    steps=list(m.events(head))
    rows=[]
    for h,_,reason,writes in steps:
        assert m.load(h,full=True)==m.load(h)
        if 'reader' not in writes:continue
        n=m.get(h,'cursor')
        answer=m.inspect(h,'save')
        assert answer['eligible']==handoff()['events'][n-1]['confirm'] and answer['permission'] is None
        assert answer['claim']['requires']==roles
        rows.append(dict(event=n,head=h,latest=m.get(h,'last observed revision'),**answer))
    assert len(rows)==11 and sum(r['eligible'] for r in rows)==5
    assert rows[0]['latest']==7 and rows[1]['latest']==8
    assert rows[2]['conditions']['requester']=='unknown' and rows[3]['eligible']
    assert m.head()==head
    for name in ('manifest','candidate'):
        entries=m.get(head,name)
        for k in entries.values():assert digest(m.bytes(k))==k
    print('historical eligibility matched',len(rows),'checks, 5 supported and 6 withheld')
    print('all',len(steps),'main snapshots matched replay; restored 22 original and 22 candidate files')
    target=rows[3]['head']
    costs={}
    for label,fun in [('warm inspect',lambda:m.inspect(target,'save')),('full reference replay',lambda:m.load(target,full=True)),('cached reference lookup',lambda:m.load(target))]:
        times=[]
        for _ in range(101):
            start=time.perf_counter_ns()
            fun()
            times.append((time.perf_counter_ns()-start)/1e6)
        costs[label]=[round(v,5) for v in [statistics.median(times),sorted(times)[95],max(times)]]
    report=dict(cold_open_ms=round(cold/1e6,4),costs_ms=costs,bytes=file.stat().st_size,steps=len(steps),receipts=rows,head=head)
    m.close()
    with tempfile.TemporaryDirectory() as t:
        for fault in ('missing','corrupt'):
            clone=Path(t)/fault
            shutil.copyfile(file,clone)
            p=Memory(clone)
            k=p.get(target,'reader')['hash'] if fault=='missing' else p.load(target)['evidence/requester']
            with p.db:
                p.db.execute('delete from blobs where id=?' if fault=='missing' else "update blobs set data=x'00' where id=?",(k,))
            assert not p.inspect(target,'save')['eligible'] and p.inspect(target,'save')['conditions']['requester']=='unavailable'
            p.close()
    print('missing reader and corrupted evidence both withheld; cold open ms',report['cold_open_ms'],'bytes',report['bytes'])
    print('ms median, p95, max',costs)
    return report
if __name__=='__main__':
    if len(sys.argv)>1:
        {'boot':boot,'resume':resume,'interrupt':interrupt}[sys.argv[1]](Path(sys.argv[2]))
    else:
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'memory.sqlite'
            for mode in ('boot','interrupt','resume'):
                p=subprocess.run([sys.executable,'-B',__file__,mode,str(path)])
                assert p.returncode==(47 if mode=='interrupt' else 0)
            report=audit(path)
            shutil.copyfile(path,D/'memory.sqlite')
            save(D/'results.json',report)
