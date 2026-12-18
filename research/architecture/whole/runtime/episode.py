"""A decision crosses a typed world, learned reader, real project receipts and append-only memory."""
TICK=None
import time
TICK=time.perf_counter_ns()
from authority import *
from portable import Compact
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import psutil,statistics
ORIGIN=read(R/'resume.json')
def began():return time.perf_counter_ns()
def ms(t):return (began()-t)/1.e6
def report(xs):
    return dict(n=len(xs),median_ms=statistics.median(xs),p95_ms=sorted(xs)[math.ceil(.95*len(xs))-1],
                worst_ms=max(xs),total_ms=sum(xs))

@dataclass(frozen=True)
class Cue:
    name:str
    trace:bytes
    queries:bytes
    prefix:bytes
    def cutoff(self):return stamp([self.name,digest(self.trace),digest(self.queries),digest(self.prefix)])
def cues(items):
    return tuple(Cue(b.name,b.trace,b.queries,b.prefix)for b in items)

def first_read(cue,compact):
    start=began()
    record=json.loads(cue.trace)
    active=read_files(record)
    table=json.loads(cue.prefix)
    ensure(rows_of(cue.name,record)==table[-len(record['state']['catalog']):],'wrong snapshot rows')
    data=dict(header=['revision','template','access','availability'],types=['text']*4,rows=table)
    offers={}
    questions={}
    for q in json.loads(cue.queries):
        ensure(q['project']==cue.name and compact.version==q['version'],'model version')
        current=compact.predict(q['wording'],data)
        for live,held in zip(current,q['base'],strict=True):
            ensure(live['plan']==held['plan'] and abs(live['probability']-held['p'])<1.e-5,'new interpretation')
        offers[q['key']]=answer(table,q)
        questions[q['key']]=q['wording']
    query=offers['f0']
    target=proposed(query)
    choice=predict_writes(record,target,active)
    uncertain=[k for k in offers if len({stamp(v['answer'])for v in offers[k]})>1]
    result=dict(case=cue.name,project=BASE['project'],parent=HEAD,scope=SCOPE,revision=record['state']['revision'],
        generation=record['state']['generation'],observed=active,submitted=target,reader_version=compact.version,
        cutoff=cue.cutoff(),proposals=[predict_writes(record,k,active)for k in record['state']['catalog']],
        languages=offers,questions=questions,advisory_disagreement=uncertain,proposal=choice,permission=None)
    return result,ms(start)

def propose(ledger,head,before,cue,index):
    case=before['case']
    plan=packet(before)
    key='whole/'+case
    scope=dict(project=plan['project'],revision=mark(before),schema='preview-claim-v1',generation=index)
    spec=dict(scope=scope,context='whole',identity={k:True for k in HARD},requires=list(HARD))
    # No effects, outcome hashes or verdicts are arguments to the proposal.
    changes={'whole/prior':head,'whole/current':plan,'whole/proposal':before,'whole/source':cue.cutoff(),
             'whole/phase':'proposal','whole/review':None,'whole/material':None,'whole/snapshot':None,
             'whole/decision':None,'context/whole':scope,'claim/'+key:spec}
    result=ledger.commit(head,'proposed use of evidence',changes,blobs=(cue.trace,cue.queries,cue.prefix))
    ensure(not ledger.inspect(result,key)['eligible'],'proof leaked before observation')
    return result,key,scope

def learn_outcome(ledger,cut,key,scope,e,registry):
    observed=e.resolve(registry)
    ensure(mark(observed)==scope['revision'],'branch changed before observation')
    ensure(ledger.get(cut,'whole/current')==packet(observed),'different target')
    pointers=dict(zip(('trace','effects','queries','prefix'),map(digest,e.blobs())))
    pointers.update(case=e.name,origin=e.origin)
    changes={'whole/material':pointers,'whole/phase':'evidence','whole/snapshot':observed['inputs']}
    after=ledger.commit(cut,'attach independent sandbox runs',changes,blobs=e.blobs())
    # Store a single complete producer statement. The memory checks keys, provenance and material.
    after=ledger.observe(after,key,'detached Flaskr response comparison',scope,observed['attempted'],
                        [digest(x) for x in e.blobs()])
    return observed,after

def surface_of(main,proof,measured,mode):
    states=support(proof['conditions'])
    surface=Surface(main,None,{},mode,measured['submitted'])
    initial=surface.read('valid')
    ensure(initial is None,'unobserved claim decided')
    surface.advance(measured=mark(measured),**states)
    ensure(surface.read('eligible')==proof['eligible'],'disagrees with checked ledger')
    return surface

def verify(ledger,head,key,scope,measured,mode,capabilities):
    proof=ledger.inspect(head,key)
    surface=surface_of(scope['revision'],proof,measured,mode)
    status=surface.read('valid')
    if status is True:
        token=capabilities.prepare(surface,ledger,head,scope['revision'])
        head=capabilities.record(token,surface,ledger,head,scope['revision'],key)
    else:
        try:surface.permit()
        except Reject:pass
        else:raise AssertionError('unexpected authorization')
    # Advice is held separately from the launch-only instruction. Repeat the old decision, never pretend a new vote.
    desired=surface.read('chosen')
    ensure(desired==BASE['brief'] and surface.read('recommendation')==BASE['recommendation'],'overwritten advice')
    surface.advance(departure=False)
    ensure(surface.read('chosen')==BASE['recommendation']and surface.read('valid')==status,'advice changed a fact')
    surface.advance(departure=True)
    reply=dict(case=measured['case'],scope=scope,read=measured['observed'],offered=measured['submitted'],
        branch=head,review=ledger.get(head,'whole/review'),supported=status,permissions=None,
        coverage=SCOPE,conditions=proof['conditions'],tests=measured['attempted'],other_attempts=measured['alternatives'],
        recommendation=surface.read('recommendation'),chosen=surface.read('chosen'),direction_scope=BASE['scope'],
        creative_disagreement=not surface.read('disagreement'),artistic_outcome=None,
        raw_question_answers=measured['unassisted'],claims=surface.dependencies(),
        role='controlled mechanical study',verified_user_intent=False,external_effect=False,
        durable=[BASE['supplied_save_goal'],BASE['goal']])
    if measured['case']=='inherited':
        reply['question']=dict(source=BASE['pending']['goal'],scope=BASE['base'],read=measured['observed'],
                              observed_marker=status,verdict='observed read and separate intervention')
    ensure(not capabilities.live,'retained process capability')
    final=ledger.commit(head,'preserve alternative and outcome',{'whole/phase':'decision','whole/decision':reply})
    return final,reply

def resume(ledger,head,key,registry):
    ensure(ledger.head()==head,'unexpected current version')
    decision=ledger.get(head,'whole/decision')
    fresh=audited(ledger,head,key,registry)
    before=ledger.get(head,'whole/proposal')
    ensure(packet(before)==packet(fresh),'changed plan in memory')
    scope=decision['scope']
    proof=ledger.inspect(head,key)
    stage=surface_of(scope['revision'],proof,fresh,'full')
    ensure(decision['supported']==stage.read('valid') and decision['conditions']==proof['conditions'],'changed evidence')
    ensure(decision['durable']==ORIGIN['hard'] and decision['chosen']==BASE['brief'],'direction or obligation lost')
    ensure(decision['permissions']is None and decision['external_effect']is False,'authority persisted')
    ensure(ledger.get(head,'intent4/state')==ledger.get(HEAD,'intent4/state'),'historical state changed')
    return stamp(decision)

def run(mode='active',workers=1,keep=False):
    first=began()
    pack,registry=artifacts()
    prepared=cues(pack)
    compact=Compact()
    early=ms(first)
    cap=Reviews(registry)
    previous=None
    stats=collections.defaultdict(list);cost=collections.defaultdict(list)
    trail=[];outcomes=[];restarts=0
    with local() as (work,_,store),contextlib.ExitStack() as cleanup:
        file=work/'journal.sqlite'
        current=store.head()
        available=store.load(current,full=True)
        for j in range(0,len(pack),8):
            group=prepared[j:j+8]
            t=began()
            if workers==1:proposals=[first_read(c,compact) for c in group]
            else:
                with ThreadPoolExecutor(workers)as pool:proposals=list(pool.map(lambda c:first_read(c,compact),group))
            cost['proposal_batch'].append(ms(t))
            for ix,(cue,(before,read_time)) in enumerate(zip(group,proposals,strict=True),start=j):
                t=began()
                evidence=pack[ix]
                ensure(cue.name==evidence.name,'foreign worker')
                pos,key,scope=propose(store,current,before,cue,ix+1)
                if previous:ensure(not store.inspect(pos,previous)['eligible'],'stale evidence survived')
                previous=key
                cut=began()
                measured,observed=learn_outcome(store,pos,key,scope,evidence,registry)
                after=began()
                final,reply=verify(store,observed,key,scope,measured,mode,cap)
                decision_time=ms(t)
                stats['reader'].append(read_time);stats['review'].append(ms(after))
                stats['observation_and_review'].append(ms(cut))
                stats['decision'].append(decision_time+read_time)
                if ix in (0,7,18,31,36):
                    restarted=began()
                    store.close()
                    store=Checkpoints(file)
                    cleanup.callback(store.close)
                    restarts+=1
                    cap=Reviews(registry)
                    ensure(resume(store,final,key,registry)==stamp(reply),'inconsistent resume')
                    cost['resume'].append(ms(restarted))
                current=final
                trail.append(dict(case=cue.name,proposal=pos,receipt=observed,decision=final))
                outcomes.append(reply)
        refs=store.load(current,full=True)
        ensure(refs==store.load(current)and all(refs.get(k)==v for k,v in available.items()),'lost input')
        for v in refs.values():store.bytes(v)
        ensure(all(ledger_tip['decision'] in store.parents for ledger_tip in trail),'lost decision')
        ensure(store.inspect(current,'save')==BASE['save'],'unrelated obligation changed')
        additional=store.depth[current]-store.depth[HEAD]
        store.close()
        if keep:
            path=RAW/'joined.sqlite'
            if not path.exists():duplicate(file,path)
            with contextlib.closing(Checkpoints(path))as check:
                ensure(check.head()==current,'saved system changed')
                ensure(resume(check,current,key,registry)==stamp(outcomes[-1]),'bad persisted replay')
    elapsed=ms(first)
    perf=dict(mode=mode,workers=workers,setup_ms=early,wall_ms=elapsed,
            peak_mib=psutil.Process().memory_info().peak_wset/2**20,decision={k:report(v)for k,v in stats.items()},
            other={k:report(v)for k,v in cost.items()})
    result=dict(root=HEAD,tip=current,declared=ORIGIN['hard'],earlier=ORIGIN['prior_events'],added=additional,trace=trail,
              issued_live_permissions=0,proven_user_intents=0,verified_marker_tests=sum(r['supported'] is True for r in outcomes),
              roots=stamp(registry),records=stamp(outcomes),example=outcomes[0],cases=len(outcomes),restarts=restarts,
              reviewed_externally=False,release=False)
    return result,outcomes,perf
def compare():
    locked=None
    rows=[]
    for mode,n in [('active',1),('full',1),('closure',1),('active',3)]:
        result,details,performance=run(mode,n,not rows)
        print(mode,n,result['cases'],result['verified_marker_tests'],round(performance['decision']['decision']['p95_ms'],1),
              round(performance['peak_mib'],1),round(performance['wall_ms'],1),flush=True)
        if locked is None:
            locked=result
            save(RAW/'completed.json',details)
        else:ensure(locked==result,'schedule changed final history')
        rows.append(performance)
    save(R/'joined.json',locked)
    if not (R/'times.json').exists():
        save(R/'times.json',dict(runs=rows,end_to_end_ms=ms(TICK)))
if __name__=='__main__':compare()
