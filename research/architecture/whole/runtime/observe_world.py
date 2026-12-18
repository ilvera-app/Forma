"""Observe a disposable project and propose participants. No grading or current outcomes of edits."""
from ancestry import *
import re,itertools,time
from html.parser import HTMLParser
sys.path.insert(0,str(P/'field/perception'))
import run as driver
from jinja2 import Environment,nodes
SOURCES=RAW/'actions'
SOURCES.mkdir(exist_ok=True)
ROUTES=read(M/'handoff.json')['routes']
INDEX=driver.INDEX
BASE=driver.HELPER
ROOT=driver.TEMPLATE
CASES=['inherited']+['trial-%02d'%j for j in range(36)]
def ticks():return time.perf_counter_ns()
def elapsed(t):return (ticks()-t)/1.e6
def cases():
    yield 'inherited',()
    i=0
    for kind,order,missing in itertools.product(range(9),range(2),range(2)):
        names=['sample-amber.html','sample-blue.html','sample-coral.html']
        if order:names.reverse()
        edits=[(ROOT+x,None if j==0 and missing else b'News') for j,x in enumerate(names)]
        def include(seq):return ('{% include '+repr(seq)+' %}').encode()
        primary=include(names)
        secondary=include(names[2:]+names[:2])
        def conditional(n):
            return b'{% if posts|length > '+str(n).encode()+b' %}'+primary+b'{% else %}'+secondary+b'{% endif %}'
        code=[primary,primary,conditional(0),conditional(8),b'<!-- '+primary+b' -->',
              b'{% set unseen %}'+primary+b'{% endset %}',primary+secondary,primary,
              b"{% include ['sample-empty.html'] ignore missing %}"][kind]
        original=driver.base[INDEX]
        if kind==1:original+=b'\n'+code+b'\n'
        elif kind==7:
            shared=driver.base[BASE]
            point=b'<section class="content">'
            ensure(shared.count(point)==1,'changed anchor')
            edits.append((BASE,shared.replace(point,point+code)))
        else:
            point=b'{% block content %}'
            ensure(original.count(point)==1,'changed index anchor')
            original=original.replace(point,point+code)
        edits.append((INDEX,original))
        yield CASES[i+1],tuple(edits)
        i+=1

def enumerate_includes(data):
    catalog=[]
    env=Environment()
    for entry in (INDEX,BASE):
        syntax=env.parse(data[entry].decode())
        for part in syntax.find_all(nodes.Include):
            try:value=part.template.as_const()
            except Exception as e:raise Missing('indirect include expression')from e
            names=[value]if isinstance(value,str)else value
            ensure(type(names)in(list,tuple),'unsupported file reference')
            for name in names:
                ensure(type(name)==str and re.fullmatch(r'[-\w]+\.html',name),'unsupported literal name')
                full=ROOT+name
                if full not in catalog:catalog.append(full)
    return catalog

def prepare(db,filename,edits):
    driver.DBPATH=str(filename)
    verify_project(db)
    if edits:driver.change(db,edits)
    return materials(db)
def materials(db):
    data=driver.resources(db)
    return dict(inputs={k:digest(x)for k,x in data.items()},catalog=enumerate_includes(data),
        generation=db.execute('select n from generation').fetchone()[0],revision=stamp(driver.snapshot(db)))
def observe(db,key,record):
    t=ticks()
    trial=driver.render(db,ROUTES[key],record)
    ms=elapsed(t)
    ensure(trial['route']==ROUTES[key],'different route')
    return dict(path=trial['route'],status=trial['status'],body=trial['body'].hex(),
                fingerprint=digest(trial['body']),reads=trial['reads'],unsupported=trial['unsupported']),ms

def hypotheses(state,prior,trace):
    names=state['catalog']
    valid=[k for k in names if k in state['inputs']]
    def filter_reads(r):
        return [k for k in names if k in state['inputs'] and r.get('file|'+k)==state['inputs'][k]]
    old=filter_reads(prior)
    fresh=filter_reads(trace['reads'])if not trace['unsupported']else []
    only=lambda items:items[0] if len(items)==1 else None
    return dict(known=names,available=valid,proposed=dict(first=names[0]if names else None,
               existing=valid[0]if valid else None,prior=only(old),observed=only(fresh)),
               reads=fresh,prior_read=old)
def record(name,edits,work,ledger):
    file=work/'instance.sqlite'
    if file.exists():file.unlink()
    duplicate(M/'consequences/app.sqlite',file)
    with contextlib.closing(sqlite3.connect(file)) as db:
        state=prepare(db,file,edits)
        prior=ledger.get(ledger.head(),'view/I')['reads']
        trace,ms=observe(db,'I',True)
        ensure(not trace['unsupported'],'unsupported observation')
        ensure(materials(db)==state,'render changed inputs')
        decisions=hypotheses(state,prior,trace)
        if name=='inherited':
            ensure([trace['status'],trace['fingerprint']]==ledger.get(ledger.head(),'value/I'),'stale preview')
            ensure(state['inputs']==ledger.get(ledger.head(),'source-map'),'bad project snapshot')
            ensure(state['generation']==ledger.get(ledger.head(),'monitor')['generation'],'generation changed')
        token='probe'+stamp([name,state,ledger.head()])[:15]
        ensure(token.encode() not in bytes.fromhex(trace['body']),'token collision')
        result=dict(state=state,source=ledger.head(),route='I',trace=trace,choices=decisions,token=token,
                    records=stamp([name,state,trace,decisions,token]),permission=None)
        save(SOURCES/(name+'.json'),result)
        return decisions,ms
def pin():
    return {f:sha(R/f)for f in ('lineage.json','resume.json','protocol.md','scenarios.md','observe_world.py','effects.py')}
def predict():
    check_lineage()
    save(R/'observer.json',pin())
    stats={}
    with local() as (work,_,ledger):
        for name,edits in cases():
            decisions,ms=record(name,edits,work,ledger)
            stats[name]=dict(ms=ms,available=len(decisions['available']),observed=len(decisions['reads']))
            if name=='inherited':print(name,decisions,flush=True)
    ensure(list(stats)==CASES,'missing proposals')
    hashes={k:sha(SOURCES/(k+'.json'))for k in CASES}
    save(R/'proposals.json',dict(files=hashes,inputs=sha(R/'observer.json')))
    if not (R/'observation-cost.json').exists():save(R/'observation-cost.json',stats)
    print('observed',len(hashes),'proposed',sum(v['observed']==1 for v in stats.values()),flush=True)
if __name__=='__main__':predict()
