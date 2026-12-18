"""Adversarial local replay. Exercise all receipts, temporary eligibility and interleaving."""
from episode import *
import authority,random
from dataclasses import replace
from unittest.mock import patch
from types import SimpleNamespace
def rejects(call,*errors):
    try:call()
    except errors:return 1
    raise AssertionError('unsupported result accepted')

def inputs(pack,registry):
    checks=Counter()
    for i,e in enumerate(pack):
        peer=pack[(i+1)%len(pack)]
        assert e.identity()==registry[e.name]
        trial=e.resolve(registry)
        for k in ('trace','effects','queries','prefix'):
            for tag,v in [('partial',getattr(e,k)[:-1]),('foreign',getattr(peer,k))]:
                new=replace(e,**{k:v})
                if getattr(new,k)==getattr(e,k):continue
                checks[tag]+=rejects(lambda:new.resolve(registry),Missing)
        for tag,v in [('case',replace(e,name=peer.name)),('lineage',replace(e,origin='older'))]:
            checks[tag]+=rejects(lambda:v.resolve(registry),Missing)
        changed=json.loads(e.effects)
        for name,r in changed['each'].items():
            if not r['I']['body']:continue
            r['I']['body']=r['I']['body']+'20'
            r['I']['fingerprint']=digest(bytes.fromhex(r['I']['body']))
            break
        bad=replace(e,effects=encode(changed))
        checks['coherent_replacement']+=rejects(lambda:bad.resolve(registry),Missing)
        q=json.loads(e.queries)
        q[0]['version']='foreign'
        bad=replace(e,queries=encode(q))
        checks['different_model']+=rejects(lambda:bad.resolve(registry),Missing)
        for k in packet(trial):
            a=packet(trial);a[k]=[a[k],'foreign']
            graph=Surface(stamp(a),mark(trial),dict.fromkeys(HARD,True))
            checks['changed_scope']+=rejects(graph.permit,Reject)
    return dict(checks)
def rolling(pack,registry):
    totals=Counter();updates=Counter()
    for e in pack:
        v=e.resolve(registry)
        s=mark(v);eligible=all(f is True for f in v['attempted'].values())
        modes={k:Surface(s,s,v['attempted'],k,v['submitted'])for k in World.strategies}
        def compare():
            ref=modes['full'].full()
            for g in modes.values():assert g.full()==ref
            totals['matched_states']+=1
        def step(changes):
            for k,g in modes.items():updates[k]+=g.advance(**changes)
            compare()
        compare()
        main=modes['active']
        totals['branches']+=rejects(main.clone().permit,Reject)
        if eligible:
            old=main.permit()
            for k,x in [('direction','new color'),('predicted',None),('concern','limitation'),('recommendation','different'),
                        ('departure',False)]:
                step({k:x})
                assert main.world.current(old)
                totals['independent_advice']+=1
            for k in [*HARD,'registered','fresh','remaining','measured','current']:
                initial=main.read(k)
                wrong=0 if k=='remaining'else 'obsolete' if k in ('measured','current') else False
                for other in (wrong,None):
                    ticket=main.permit()
                    step({k:other})
                    assert not main.world.current(ticket) and main.read('eligible') is False
                    totals['missing_or_refuted']+=rejects(main.permit,Reject)
                    step({k:initial})
                    assert main.read('eligible') is True and not main.world.current(ticket)
                    totals['old_invalid_after_restore']+=1
            ticket=main.permit()
            step({'current':s})
            assert not main.world.current(ticket)
            totals['same_bytes_replaced']+=1
        else:
            totals['no_eligibility']+=rejects(main.permit,Reject)
            step(dict.fromkeys(HARD,True))
            step({'registered':False})
            totals['no_registration']+=rejects(main.permit,Reject)
        for k,g in modes.items():
            copy=World.load(g.world.dump())
            assert copy.values==g.world.values and copy.reads==g.world.reads
            totals['graph_replay']+=1
    return dict(tests=dict(totals),derived_evaluations=dict(updates))
def collision(pack,registry):
    counts=Counter()
    with ThreadPoolExecutor(max_workers=2)as pool:
        for i in range(120):
            e=pack[i%len(pack)]
            base=Surface(e.identity(),e.identity(),dict.fromkeys(HARD,True))
            ticket=base.permit()
            a=base.propose({'remaining':0},'budget spent')
            b=base.propose({'fresh':False},'new environment')
            barrier=threading.Barrier(2)
            def run(x):
                barrier.wait(timeout=30)
                try:base.world.commit(x)
                except Reject:return 'stale'
                return 'installed'
            result=Counter(pool.map(run,[a,b]))
            assert result=={'stale':1,'installed':1}
            assert not base.world.current(ticket)and not base.read('eligible')
            counts.update(result)
            assert base.world.revision==1
        for e in pack:
            gate=threading.Event()
            taken=threading.Event()
            def worker():
                result=e.resolve(registry)
                taken.set()
                if not gate.wait(timeout=30):raise RuntimeError('wait timed out')
                return result
            future=pool.submit(worker)
            assert taken.wait(timeout=30)
            graph=Surface(e.identity(),e.identity(),dict.fromkeys(HARD,True))
            thought=graph.propose({'measured':e.identity()},'computed receipt')
            graph.advance(fresh=False)
            gate.set()
            assert future.result()['case']==e.name
            counts['work_discarded']+=rejects(lambda:graph.world.commit(thought),Reject)
            counts['invalid_after_cancellation']+=rejects(graph.permit,Reject)
    return dict(counts)

def journal(pack,registry):
    counts=Counter()
    compact=Compact()
    with local()as (work,_,ledger):
        head=ledger.head()
        permit=Reviews(registry)
        _,evid=next((i,e)for i,e in enumerate(pack)if e.name=='inherited')
        cue=cues([evid])[0]
        before,_=first_read(cue,compact)
        h,key,scope=propose(ledger,head,before,cue,1)
        v,h=learn_outcome(ledger,h,key,scope,evid,registry)
        claim=scope['revision']
        proof=ledger.inspect(h,key)
        g=surface_of(claim,proof,v,'active')
        assert proof['eligible'] and g.read('valid')is True
        def issue():return permit.prepare(g,ledger,h,claim)
        def record(token,authority=permit,graph=g,db=ledger):
            return authority.record(token,graph,db,h,claim,key)
        token=issue()
        counts['restart']+=rejects(lambda:record(token,Reviews(registry)),Conflict)
        assert permit.cancel(token)
        counts['cancelled']+=rejects(lambda:record(token),Conflict)
        token=issue()
        counts['expired']+=0
        with patch.object(authority,'time',SimpleNamespace(monotonic=lambda:time.monotonic()+3600)):
            counts['expired']+=rejects(lambda:record(token),Conflict)
        token=issue()
        g.advance(remaining=0)
        counts['spent_budget']+=rejects(lambda:record(token),Conflict)
        g.advance(remaining=1)
        token=issue()
        counts['forked']+=rejects(lambda:record(token,graph=g.clone()),Conflict)
        with contextlib.closing(Checkpoints(work/'journal.sqlite'))as peer:
            token=issue()
            counts['wrong_session']+=rejects(lambda:record(token,db=peer),Conflict)
        # Real bytes change under a stored digest after one successful check.
        altered=ledger.get(h,'whole/material')['effects']
        b=ledger.bytes(altered)
        token=issue()
        with ledger.db:ledger.db.execute('update blobs set data=? where id=?',(b+b' ',altered))
        counts['storage_corrupt']+=rejects(lambda:record(token),Missing,Conflict)
        with ledger.db:ledger.db.execute('update blobs set data=? where id=?',(b,altered))
        assert ledger.head()==h
        token=issue()
        other=issue()
        success=record(token)
        counts['consumed']+=rejects(lambda:record(token),Conflict)
        counts['moved_head']+=rejects(lambda:record(other),Conflict)
        h=success
        approval=issue()
        h2=ledger.observe(h,key,'separate counterexample',scope,{'status':False},[altered])
        counts['new_counterevidence']+=rejects(lambda:record(approval),Conflict)
        new=ledger.inspect(h2,key)
        assert new['conditions']['status']=='disputed' and not new['eligible']
        disputed=surface_of(claim,new,v,'active')
        counts['disputed']+=rejects(disputed.permit,Reject)
        assert not permit.live
        # Fabricating a positive graph and a second receipt does not change the pinned direct evidence.
        bad=next(e for e in pack if e.resolve(registry)['attempted']['body_preserved']is False)
        c=cues([bad])[0]
        before,_=first_read(c,compact)
        head,k2,s2=propose(ledger,h2,before,c,2)
        assert not ledger.inspect(head,key)['eligible']
        bad_state,h3=learn_outcome(ledger,head,k2,s2,bad,registry)
        fake=Surface(mark(bad_state),mark(bad_state),dict.fromkeys(HARD,True))
        token=permit.prepare(fake,ledger,h3,mark(bad_state))
        counts['forged_belief']+=rejects(lambda:permit.record(token,fake,ledger,h3,mark(bad_state),k2),Conflict)
        assert ledger.head()==h3 and not permit.live
        counts['stale_writer']+=rejects(lambda:ledger.commit(h,'obsolete',{'whole/current':'unbound'}),Conflict)
        counts['no_imagined']+=rejects(lambda:ledger.commit(h3,'invented',{'evidence/new':dict(origin='imagined')}),Conflict)
        assert ledger.head()==h3
    return dict(counts)

def race_disk():
    with local()as(work,_,ledger):
        base=ledger.head()
        fence=threading.Barrier(2)
        def once(i):
            with contextlib.closing(Checkpoints(work/'journal.sqlite'))as peer:
                last=peer.head()
                assert last==base
                fence.wait(timeout=30)
                try:peer.commit(last,'worker result',{'whole/contested':i})
                except Conflict:return 'stale'
                return 'installed'
        with ThreadPoolExecutor(2)as pool:
            result=Counter(pool.map(once,range(2)))
        assert result=={'installed':1,'stale':1}and ledger.head()!=base
        return dict(result)
def main():
    assert __debug__
    pack,registry=artifacts()
    r=dict(fixed=sha(R/'challenge.md'),roots=stamp(registry),old=sha(R/'joined.json'))
    for tag,fn in [('boundaries',inputs),('dynamics',rolling),('overlap',collision),('memory',journal)]:
        r[tag]=fn(pack,registry)
        print(tag,r[tag],flush=True)
    r['disk']=race_disk()
    print('disk',r['disk'],flush=True)
    r['program']={k:sha(R/k)for k in ['episode.py','authority.py','bindings.py','challenge.py']}
    save(R/'challenge.json',r)
if __name__=='__main__':main()
