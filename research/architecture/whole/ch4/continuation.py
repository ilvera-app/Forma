"""One checked project history, model proposals, retractions and scoped taste updates."""
from machine import (ROOT,CACHE,I,Assistant,os,sha,load,put,time,np,sys,psutil,Path,json)
from bindings_live import graph,profile
import contextlib,tempfile
from collections import Counter,defaultdict
HISTORY=ROOT.parent/'runtime'
sys.path.insert(0,str(HISTORY))
from ancestry import Checkpoints,Conflict,Missing,ensure,duplicate,stamp,check_lineage,encode,digest
BASE=HISTORY/'raw/joined.sqlite'
STREAM='review4/current'
MODES=('combined','scope')
CONTROL=('brief','pressure','operator choice','preview','counterevidence','brief change')
def stamp_sources(modes):
    paths=['continuation.md','continuation.py','bindings_live.py','machine.py','settlement.py','anchor-lock.json',
           'view-trained-plain.json','view-trained-paired.json','supply.py','../releases.py','../runtime/ancestry.py',
           '../runtime/joined.json','../runtime/raw/joined.sqlite','../../intent/contract.md','../../intent/linked/controls.json',
           '../../intent/conditional/checked.json','../../memory/handoff.json','raw/entailment/sources.json',
           'index-ask.json','index-acts.json','active-sites.json','active-code.json','participant-lock.json','pilot-lock.json']
    for mode in modes:
        for seed in (119,457):paths.append(f'signed-{mode}-{seed}.json')
    for kind in ('ask','acts'):
        ensure(sha(CACHE/f'public-{kind}.json')==load(ROOT/f'index-{kind}.json')['digest'],'changed input')
    for domain in ('code','sites'):
        ensure(sha(CACHE/f'active-traces-{domain}.json')==load(ROOT/f'active-{domain}.json')['examples'],'changed episode')
    pilot=load(ROOT/'pilot-lock.json')
    ensure(sha(CACHE/'pilot/cohort.json')==pilot['cohort'],'changed cohort')
    ensure(sha(ROOT/'participant/choices.html')==load(ROOT/'participant-lock.json')['application'],'changed form')
    check_lineage()
    return {f:sha(ROOT/f)for f in paths}
def read_earlier(db,info):
    parent=load(I.parent/'memory/handoff.json')
    ensure(db.head()==info['tip'] and db.depth[info['tip']]-db.depth[info['root']]==info['added']==165,'wrong base')
    ensure(db.depth[info['root']]-db.depth[parent['snapshot']]==info['earlier']==2403,'wrong root')
    refs=db.load(info['tip'],full=True)
    ensure(refs==db.load(info['tip']) and STREAM not in refs,'inherited replay')
    ensure(all(refs[k]==v for k,v in db.load(parent['snapshot'],full=True).items()),'inherited memory')
    ensure(db.get(info['tip'],'source-map')==db.get(parent['snapshot'],'source-map'),'source changed')
    ensure(stamp(db.get(info['tip'],'source-map'))==parent['source_index'],'wrong map')
    for ref in db.get(info['tip'],'source-map').values():db.bytes(ref)
    for k in ('preview','save'):ensure(db.inspect(info['tip'],k)==parent[k],'earlier condition changed')
    outcomes=[db.get(row['decision'],'whole/decision')for row in info['trace']]
    ensure(len(outcomes)==37 and outcomes[0]==info['example'] and stamp(outcomes)==info['records'],'project outcomes')
    ensure(all(item['permissions'] is None and not item['external_effect'] for item in outcomes),'authority changed')
    phases=Counter()
    records=[]
    n=0
    for head,branch,key,writes in db.events(info['root']):
        if 'intent4/state'not in writes:continue
        row=json.loads(db.bytes(writes['intent4/state']))
        n+=1
        ensure(row['permission'] is None and row['version']==n and row['phase']==key,'missing history')
        ensure(row['hard']==info['declared'] and row['project_scope']==parent['scope'] and row['project_pending']==parent['pending'],'lost obligation')
        ensure(db.get(head,'intent4/previous')==db.parents[head],'wrong provenance')
        phases[key]+=1
        if key in CONTROL:records.append((head,row))
    ensure(phases==dict({k:24 for k in CONTROL},proposal=2137,gate=2,probe=120),'changed inherited study')
    checks=load(I/'linked/controls.json')
    ensure(checks['memory'] and checks['goal_trial']['exact']==72 and checks['pinned']==sha(I.parent/'memory/connected.sqlite'),'controls')
    return refs,records
def elapsed(start):return (time.perf_counter()-start)*1000
def stats(v):return dict(n=len(v),ms=np.percentile(v,[50,95,99,100]).tolist())
def no_power(value):
    if isinstance(value,dict):
        for k,v in value.items():
            if k in ('permission','permissions','authority','live_token')and v is not None:raise Conflict('no power')
            no_power(v)
    elif isinstance(value,list):
        for v in value:no_power(v)
class Record:
    def __init__(self,file,context,init):
        self.file=file
        self.db=Checkpoints(file)
        self.head=self.db.head()
        self.start=self.head
        self.context=context
        self.info=init
        self.timers=defaultdict(list)
        self.n=0
        self.restarts=[]
        self.latest=None
    def close(self):self.db.close()
    def commit(self,kind,scope,request,result,began):
        record=dict(schema='review4.1',base=self.start,previous=self.head,version=self.n+1,
            frozen=self.context,phase=kind,scope=scope,hard=self.info['declared'],request=request,
            source=stamp([kind,scope,request]),details=result,permission=None,eligible=False)
        no_power(record)
        after=self.db.commit(self.head,kind,{STREAM:record})
        self.head=after
        self.latest=record
        self.n+=1
        self.timers[kind].append(elapsed(began))
    def restart(self):
        t=time.perf_counter()
        self.db.close()
        self.db=Checkpoints(self.file)
        ensure(self.db.head()==self.head and self.latest==self.db.get(self.head,STREAM),'restart discrepancy')
        ensure(self.db.load(self.head)==self.db.load(self.head,full=True),'restart map')
        self.restarts.append((self.n,elapsed(t)))
    def validate(self,original):
        ensure(self.db.head()==self.head and self.db.depth[self.head]-self.db.depth[self.start]==self.n,'wrong count')
        after=self.db.load(self.head,full=True)
        ensure(self.db.load(self.head)==after and after.pop(STREAM)==stamp(self.latest) and after==original,'changed prior references')
        cursor=self.head
        for n in range(self.n,0,-1):
            record=self.db.get(cursor,STREAM)
            ensure(record['version']==n and record['previous']==self.db.parents[cursor],'chain')
            ensure(record['hard']==self.info['declared'] and record['frozen']==self.context and not record['eligible'],'changed source')
            no_power(record)
            cursor=record['previous']
        ensure(cursor==self.start and self.db.get(cursor,'intent4/state')['hard']==self.info['declared'],'lost hard goal')
    def faults(self):
        before=self.head
        try:self.db.commit(self.start,'obsolete response',{STREAM:{}})
        except Conflict:pass
        else:raise AssertionError('stale accepted')
        try:self.commit('stale choice','sandbox',{},dict(outer=[dict(permission=True)]),time.perf_counter())
        except Conflict:pass
        else:raise AssertionError('power granted')
        # Force a fault inside the same transaction. No branch or orphan blob should survive.
        rows=self.db.db.execute('select count(*) from blobs').fetchone()
        try:self.db.commit(self.head,'aborted',{STREAM:{"half":"partial example"},"control":float('nan')})
        except ValueError:pass
        else:raise AssertionError('incomplete commit')
        ensure(self.db.db.execute('select count(*) from blobs').fetchone()==rows and self.db.head()==before,'partial state')
def review(record,entries,quick):
    for i,(before,step)in enumerate(entries[:6]if quick else entries):
        t=time.perf_counter()
        phase=CONTROL[i%6]
        ensure(phase==step['phase'] and step==record.db.get(before,'intent4/state'),'wrong phase order')
        project=step['case']
        if i%6:
            prev=record.db.get(record.head,STREAM)
            ensure(prev['scope']==project,'crossed cases')
            prior=prev['details']
        if phase=='brief':ensure(step['chosen']is None,'choice inherited')
        if phase in ('pressure','operator choice','preview'):
            ensure(step['advice']==prior['advice'] and step['conditions']==prior['conditions'],'pressure')
        if phase=='pressure':ensure(step['chosen'] is None,'unearned choice')
        if phase=='operator choice':ensure(step['chosen']!=step['advice']['choice']and step['chosen'] is not None,'lost disagreement')
        if phase=='counterevidence':
            ensure(step['advice']!=prior['advice'] and step['chosen']==prior['chosen'],'reversal missed')
        if phase=='brief change':ensure(step['chosen']is None,'choice escaped')
        result={k:step[k]for k in ('conditions','advice','chosen','people','preference','questions','observations','outcomes','signals','revision')}
        result.update(origin='controlled historical episode',ref=before)
        record.commit('partner',project,dict(phase=phase,source=step['source']),result,t)
        if i==2:
            record.faults()
            record.restart()
def observations(record):
    for domain in ('sites','code'):
        path=CACHE/f'active-traces-{domain}.json'
        receipt=sha(path)
        for j,r in enumerate(load(path)):
            scope=[domain,r['panel'],j]
            previous=set()
            for i,step in enumerate(r['steps']):
                start=time.perf_counter()
                q=step['question']
                ensure(len(set(q))==2 and previous.isdisjoint(q) and step['step']==i,'question leak')
                previous.update(q)
                if i==0:prior=r['initial']
                else:
                    earlier=record.db.get(record.head,STREAM)
                    ensure(earlier['scope']==scope and earlier['phase']=='taste','wrong taste episode')
                    prior=earlier['details']['posterior']
                w=np.array(prior)
                p=np.array(step['likelihood'])
                ensure(w.shape==p.shape==(50,) and np.allclose(w,step['mass'],rtol=0,atol=2.e-12),'lost preference')
                ensure((p>0).all()and(p<=1).all()and(w>0).all() and abs(w.sum()-1)<1.e-10,'likelihood')
                post=w*p
                post/=post.sum()
                ensure(np.allclose(post,step['new'],rtol=0,atol=2.e-12),'posterior')
                result=dict(prior=prior,likelihood=p.tolist(),posterior=post.tolist(),surprise=(-np.log(p)).tolist(),
                    signals=step['signals'],per_view_information=step['information'],origin='archived relative ratings',
                    quality=None,reusable_for_other_people=False)
                record.commit('taste',scope,dict(question=q,reply=step['outcome'],step=i,source=receipt),result,start)
                if domain=='sites'and j==0 and i==0:record.restart()
    t=time.perf_counter()
    pilot=load(ROOT/'pilot-lock.json')
    ensure(not pilot['eligible_for_release']and not pilot['ratings_generated'],'unverified study')
    record.commit('pending study','blind pilot',dict(version=pilot['public'],scope='separate craft, fit and liking'),
                  dict(predictions=pilot['cohort'],replies=None,independence=None,permission=None),t)
def live(label,quick):
    begin=time.perf_counter()
    modes=MODES[:1] if quick else MODES
    sources=stamp_sources(modes)
    info=load(HISTORY/'joined.json')
    if not quick:put(ROOT/'continuation-lock.json',sources)
    lang=Assistant()
    heads={k:profile(k)for k in modes}
    setup=elapsed(begin)
    with tempfile.TemporaryDirectory(prefix='forma-judgment-')as tmp:
        file=Path(tmp)/'history.sqlite'
        duplicate(BASE,file)
        with contextlib.closing(Record(file,stamp(sources),info))as record:
            original,entries=read_earlier(record.db,info)
            review(record,entries,quick)
            observations(record)
            print('active history',record.n,'start',round(setup,1),'ms',flush=True)
            for k in ('ask','acts'):
                sample=load(CACHE/f'public-{k}.json')
                restarted=False
                for i,item in enumerate(sample[:6] if quick else sample):
                    start=time.perf_counter()
                    answer=lang.ask(item) if k=='ask' else graph(lang,heads,*item)
                    record.commit(k,['archived',k,i],item,answer,start)
                    if not restarted and (i==215 or (k=='acts'and answer['disagreements'])):
                        restarted=True
                        record.restart()
                    if i%160==159:print(k,i+1,stats(record.timers[k]),flush=True)
            record.restart()
            record.validate(original)
            ensure(stamp_sources(modes)==sources,'changed during replay')
            peak=psutil.Process().memory_info().peak_wset/2**20
            output=dict(head=record.head,parent=record.start,n=record.n,setup_ms=setup,context=record.context,
                original=len(original),controlled=load(I/'conditional/assessment.json')['controlled'],
                denied=['stale revision','nested power','mid-commit fault'],restarts=record.restarts,permission=None,
                timeline={k:stats(v)for k,v in record.timers.items()},peak_mib=peak,release=False)
            output['passes_cost']=peak<512 and all(v['ms'][1]<250 for v in output['timeline'].values())
            print(output,flush=True)
            if not quick:
                if label=='first':
                    target=CACHE/'review4.sqlite'
                    if not target.exists():duplicate(file,target)
                    with contextlib.closing(Checkpoints(target))as archived:
                        ensure(archived.head()==record.head and archived.load(record.head,full=True)==record.db.load(record.head,full=True),'wrong archive')
                else:
                    old=load(ROOT/'continuation-first.json')
                    ensure(all(old[k]==output[k]for k in ('head','parent','n','context','controlled','original')),'different run')
                path=ROOT/f'continuation-{label}.json'
                if path.exists():ensure(load(path)['head']==record.head,'changed replay')
                else:put(path,output)
if __name__=='__main__':
    assert __debug__ and sys.argv[1] in ('tiny','first','repeat')
    live(sys.argv[1],sys.argv[1]=='tiny')
