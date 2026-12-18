"""One pinned development handoff. Never authorizes a live action."""
from pathlib import Path
import sqlite3,sys,tempfile,subprocess
from store import Memory, Missing, Conflict, encode, digest, json
from checkpoint import Checkpoints
from ownership import check_plan,reject
from review import copy_store
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D/'recall'))
from recall import search

def build(path):
    copy_store(D/'consequences/memory.sqlite',path)
    m=Checkpoints(path)
    base=m.head()
    db=sqlite3.connect((D/'consequences/app.sqlite').as_uri()+'?mode=ro',uri=True)
    inputs=dict(db.execute('select name,content from inputs'))
    monitor=m.get(base,'monitor')
    assert db.execute('select n from generation').fetchone()[0]==monitor['generation']
    db.close()
    for k,v in m.get(base,'view/I')['reads'].items():
        if k.startswith('file|'):assert digest(inputs[k[5:]])==v
    library=Memory(D/'recall/episodes.sqlite')
    origin=library.head()
    assert origin==json.loads((D/'recall/verified.json').read_text())['head']
    shared={'library/'+k:library.get(origin,k) for k in library.load(origin)}
    library.close()
    # Use a witnessed change sequence from the same project as local recall.
    previews=[h for h,_,_,w in m.events(base) if 'monitor' in w]
    assert len(previews)==25
    scope=dict(project=m.get(base,'project'),revision=base,schema='preview-v1',
               generation=monitor['generation'])
    status,html=m.get(base,'value/I')
    identity={'route':monitor['routes']['I'],'status':status,'digest':html}
    spec=dict(scope=scope,context='preview',identity=identity,requires=list(identity))
    question=dict(goal='Identify the active index template before revising the banner.',brief=m.get(base,'direction/launch'),
        trigger='A changed template can leave the page identical.',
        alternatives=['preferred banner selected','fallback still selected'],
        tried=previews[6:10],next='Check which banner the index reads at this revision.',
        stop='Goal, brief or snapshot changed, or budget or permission unavailable.',cost=1)
    changes={'library-origin':origin,'source-map':{k:digest(v) for k,v in inputs.items()},
             'base':base,'context/preview':scope,'claim/preview':spec,
             'question/banner':question,'goal/banner':question['goal'],'episode/banner':previews[6:10],
             'analogy/query':7,**shared}
    h=m.commit(base,'join observed preview, project and prior episodes',changes,blobs=inputs.values())
    h=m.observe(h,'preview','captured index',scope,identity,[html,digest(inputs['flaskr/templates/banner.html'])])
    # Competing proposals share a parent. Preserve the losing proposal without applying it.
    peer=Checkpoints(path)
    assert peer.head()==h
    a=m.commit(h,'first proposal',{'proposal/one':dict(parent=h,choice='keep preferred banner')})
    b={'proposal/two':dict(parent=h,choice='restore fallback')}
    reject(lambda:peer.commit(h,'stale proposal',b))
    assert peer.get(h,'question/banner')==question
    peer.close()
    final=m.commit(a,'preserve alternative for review',b)
    m.close()
    return final

class Pinned:
    def __init__(self,m,h,full=False):
        self.m=m
        self.h=h
        self.refs=m.load(h,full=full)
    def get(self,name):
        if name not in self.refs:raise Missing(name)
        return json.loads(self.m.bytes(self.refs[name]))
    def inspect(self,claim):
        # The reference path resolves every condition through the replayed map.
        class Snapshot(Memory):
            def get(inner,h,k):
                if h!=self.h:raise Missing(h)
                return self.get(k)
        adapter=Snapshot.__new__(Snapshot)
        adapter.db=self.m.db
        return adapter.inspect(self.h,claim)

def handoff(m,h,full=False):
    p=Pinned(m,h,full)
    get=p.get
    source=get('source-map')
    proof=p.inspect('preview')
    status,html=get('value/I')
    monitor=get('monitor')
    reader=get('view/I')
    banner='flaskr/templates/banner.html'
    target=source[banner]
    actual={'route':monitor['routes']['I'],'status':status,'digest':html}
    if (actual!=proof['claim']['identity'] or reader['reads'].get('file|'+banner)!=target
        or reader['unsupported'] or monitor['generation']!=proof['claim']['scope']['generation']
        or get('base')!=proof['claim']['scope']['revision'] or get('project')!=proof['claim']['scope']['project']):
        raise Missing('preview scope')
    exact={}
    for name,key in [('banner',target),('html',html),('reader',source['flaskr/blog.py'])]:
        raw=m.bytes(key)
        exact[name]=dict(ref=key,length=len(raw))
    history=[]
    for old in get('episode/banner'):
        if full:
            past=Pinned(m,old,True)
            view,output=past.get('view/I'),past.get('value/I')
        else:
            view,output=m.get(old,'view/I'),m.get(old,'value/I')
        selected=[k for k in view['reads'] if k.startswith('file|') and k.endswith(('banner.html','alt.html'))]
        history.append(dict(head=old,sources=selected,output=output))
    # Supplied telemetry query exercises recall. Never fills a project obligation.
    episodes={k[8:]:get(k) for k in p.refs if k.startswith('library/episode/')}
    idx=get('analogy/query')
    trace=get('library/queries')[idx]['values']
    hits=search(episodes,trace)
    evidence=get('library/decisions')[idx]
    matches=get('library/proposals')[idx]['matches']
    if [list(v) for v in hits]!=matches or len(hits)!=1:raise Missing('episode')
    key,mapping=hits[0]
    n=evidence['first']
    if n is None or evidence['predicted'][n]==evidence['actual'][n]:raise Missing('counterexample')
    analogy=dict(origin=get('library-origin'),episode=key,permutation=mapping,
        original=episodes[key]['sql'],observations=episodes[key]['values'][mapping],
        example=get('library/fresh')[n],predicted=evidence['predicted'][n],
        observed=evidence['actual'][n],status='rejected')
    return dict(snapshot=h,base=get('base'),project=get('project'),branch=proof['branch'],
        paths=len(source),routes=monitor['routes'],generation=monitor['generation'],
        coverage='Managed preview and supplied receipt history only',archived_research_request=get('request'),
        supplied_save_goal=get('goal'),goal=get('goal/banner'),goal_origin='supplied test',
        creative_direction_origin='supplied test',analogy_origin='supplied telemetry query',
        preview=proof,save=p.inspect('save'),exact=exact,
        source_index=p.refs['source-map'],project_history=history,analogy=analogy,
        proposals=[get('proposal/one'),get('proposal/two')],pending=get('question/banner'),
        brief=get('direction/launch'),recommendation=get('recommendation/launch'),
        brand=get('brand/default'),outcome=get('measured/launch'),scope='launch only',
        permission=None,extra_paths=sum(k.startswith('stress/') for k in p.refs))

def read(m,h,full=False):
    outer=m.db.in_transaction
    if not outer:m.db.execute('begin')
    try:
        result=handoff(m,h,full)
        if not outer:m.db.commit()
        return result
    except (Missing,KeyError,IndexError,TypeError,ValueError) as e:
        return dict(snapshot=h,unavailable=str(e),permission=None)
    finally:
        if not outer and m.db.in_transaction:m.db.rollback()

def resume(m,h,goal,brief,allowed,budget):
    # This returns a planning decision only. No external work starts here.
    with m.transaction():
        if m.head()!=h:return 'obsolete'
        view=read(m,h)
        if 'unavailable' in view or not view['preview']['eligible']:return 'blocked'
        q=view['pending']
        if goal!=q['goal'] or goal!=view['goal'] or brief!=q['brief'] or brief!=view['brief']:return 'retire'
        if allowed is not True or type(budget)!=int or budget<q['cost']:return 'paused'
        return 'ready for review'

def validate(path,out):
    m=Checkpoints(path)
    h=m.head()
    a=read(m,h)
    assert 'unavailable' not in a,a
    assert a==read(m,h,True)
    assert a['preview']['eligible'] and not a['save']['eligible'] and a['permission'] is None
    assert a['proposals'][0]['parent']==a['proposals'][1]['parent']
    assert a['proposals'][0]['choice']!=a['proposals'][1]['choice']
    assert a['analogy']['predicted']==10 and a['analogy']['observed']==23
    x,y,z,t=a['project_history']
    assert x['sources']!=y['sources'] and x['output']==y['output']==z['output']!=t['output']
    goal,brief=a['goal'],a['brief']
    for g,b,p,c,answer in [(goal,brief,True,1,'ready for review'),('changed',brief,True,1,'retire'),
          (goal,'changed',True,1,'retire'),(goal,brief,False,1,'paused'),(goal,brief,True,0,'paused')]:
        assert resume(m,h,g,b,p,c)==answer
    out.write_text(json.dumps(a,indent=2))
    m.close()
    with tempfile.TemporaryDirectory() as tmp:
        clone=Path(tmp)/'copy'
        copy_store(path,clone)
        m=Checkpoints(clone)
        for ref in [a['exact']['banner']['ref'],m.load(h)['library/decisions']]:
            raw=m.bytes(ref)
            with m.db:m.db.execute('delete from blobs where id=?',(ref,))
            assert 'unavailable' in read(m,h) and resume(m,h,goal,brief,True,2)=='blocked'
            with m.db:m.db.execute('insert into blobs values (?,?)',(ref,raw))
            assert read(m,h)==a
        new=m.commit(h,'changed brief',{'direction/launch':'replacement'})
        assert resume(m,h,goal,brief,True,2)=='obsolete'
        assert resume(m,new,goal,'replacement',True,2)=='retire'
        assert read(m,h)==a
        m.close()
    print('Restart, pinned history, proposal conflict, exact recovery, two loss controls, counterexample and resume gates passed.')

if __name__=='__main__':
    check_plan()
    if len(sys.argv)>1:
        validate(Path(sys.argv[1]),Path(sys.argv[2]))
    else:
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'demo'
            build(path)
            subprocess.run([sys.executable,'-B',__file__,str(path),str(D/'handoff.json')],check=True)
            copy_store(path,D/'connected.sqlite')
