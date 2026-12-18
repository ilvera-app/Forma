"""Choose only on distinguishing evidence. Reuse existing priors separately from observations."""
from transfer import load,lock,sha,RAW,D,Guest,key,unsupported
from collections import Counter
import itertools,ast,json,sys,math

def decision(identity,record,pinned):
    # A caller must supply the fingerprint from a separate trusted index.
    if not pinned or not record or record.get('id')!=identity or key(record)!=pinned:
        raise ValueError('unknown evidence')
    runs=record.get('outcomes')
    if record.get('status')!='compared' or not isinstance(runs,list) or len(runs)!=2:
        return None
    if sorted(runs)!=['fail','pass']:return None
    return runs.index('pass')

def assertion(prompt):
    source,=[s for s in prompt.splitlines() if s.startswith('assert ')]
    try:
        stmt,=ast.parse(source).body
        if not isinstance(stmt,ast.Assert) or stmt.msg is not None:return
        cond=stmt.test
        if not isinstance(cond,ast.Compare) or len(cond.ops)!=1 or not isinstance(cond.ops[0],ast.Eq):return
        call=cond.left
        if not isinstance(call,ast.Call) or not isinstance(call.func,ast.Name) or call.keywords:return
        for arg in call.args+[cond.comparators[0]]:ast.literal_eval(arg)
        return 'from code import '+call.func.id,source
    except (ValueError,SyntaxError):return

def observe():
    guest=Guest()
    records=[]
    rows=load('transfer-predictions.json')['records']
    for original,r in zip(rows,load('raw/transfer-x.json'),strict=True):
        assert original['id']==r['id']
        status=original['status']
        outcomes=original['outcomes']
        panel='base'
        if status=='interface':
            panel='prompt'
            pair=r['choices']
            example=assertion(r['instruction'])
            if not example:status='invalid example'
            elif any(unsupported(src) for src in [*pair,*example]):status='unsupported'
            else:
                outcomes=[guest.check(src,*example) for src in pair]
                status='incomplete' if set(outcomes)-{'pass','fail'} else 'compared'
        records.append(dict(id=original['id'],panel=panel,status=status,outcomes=outcomes))
    path=D/'challenge-records.json'
    if path.exists():assert load(path)==records
    else:
        with path.open('x') as out:json.dump(records,out,indent=1)
    pins={r['id']:key(r) for r in records}
    assert len(pins)==660
    path=D/'challenge-index.json'
    if path.exists():assert load(path)==pins
    else:
        with path.open('x') as out:json.dump(pins,out,indent=1)

def rotation():
    result={}
    for mode in ('priority','rotate'):
        total=Counter()
        failures=[]
        for r in load('expanded.json'):
            if r['status']!='complete':continue
            n=len(r['priority'])
            assert n>2
            sets=[r['priority'][:2]] if mode=='priority' else list(itertools.combinations(range(n),2))
            counts=Counter()
            for shown in sets:
                outputs=['pass' if all(t[j]=='pass' for j in shown) else 'fail' for t in r['runs'][1:]]
                observed=dict(id=r['id'],status='compared',outcomes=outputs)
                # Reconstruct the observed example from the pinned matrix.
                chosen=decision(r['id'],observed,key(observed))
                counts['tasks']+=1
                if chosen is None:
                    counts['withheld']+=1
                    continue
                counts['selected']+=1
                rows=r['runs'][1:]
                visible=set(shown)
                remains=[j for j in range(n) if j not in visible]
                if all(rows[chosen][j]=='pass' for j in remains):
                    counts['passed']+=1
                else:
                    counts['failed']+=1
                    counts['working_alternative']+=set(rows[1-chosen])=={'pass'}
                    failures.append(r['task'])
            total.update({k:v/len(sets) for k,v in counts.items()})
        assert round(total['tasks'])==51
        result[mode]=dict(weighted=total,rate=total['passed']/total['selected'],failures=sorted(set(failures)))
    return result

def verify():
    index=load('challenge-index.json')
    observations=load('challenge-records.json')
    raw=load('raw/transfer-x.json')
    assert len(observations)==len(index)==len(raw)==660
    assert len({r['id'] for r in observations})==660
    decisions={}
    for r,obs in zip(raw,observations,strict=True):
        uid=r['id']
        assert uid==key([len(decisions),{k:v for k,v in r.items() if k!='id'}])
        pin=index[uid]
        pick=decision(uid,obs,pin)
        if pick!=None:assert obs['outcomes'][pick]=='pass'
        decisions[uid]=pick
        for params in [(uid,dict(obs,status='altered'),pin),('another',obs,pin),(uid,obs,'')]:
            try:decision(*params)
            except ValueError:pass
            else:raise AssertionError('stale evidence')
    labels=load('raw/transfer-y.json')
    result={}
    for panel in ('base','prompt','all'):
        stats=Counter(selected=0,correct=0,wrong=0)
        tasks=set()
        for o,r in zip(observations,raw,strict=True):
            if panel!='all' and o['panel']!=panel:continue
            stats['rows']+=1
            pick=decisions[o['id']]
            if pick is None:
                stats['withheld']+=1
                if o['status']=='compared':stats['both_pass' if o['outcomes'][0]=='pass' else 'both_fail']+=1
                else:stats[o['status']]+=1
            else:
                tasks.add(r['task_id'])
                stats['selected']+=1
                stats['correct' if pick==labels[o['id']] else 'wrong']+=1
        stats['selected_tasks']=len(tasks)
        result[panel]=stats
    obj=dict(correctness=result,lbpp=rotation(),rejected_edits=3*len(index),release=False,permission=None)
    print(obj)
    path=D/'challenge-results.json'
    if path.exists():assert load(path)==obj
    else:path.write_text(json.dumps(obj,indent=2))

if __name__=='__main__':
    assert __debug__ and lock()==load('transfer-lock.json')
    assert sha(D/'transfer-predictions.json')==(D/'transfer-digest.txt').read_text()
    assert sha(D/'expanded.json')==load(D.parent/'conditional/paired-lock.json')['../independent/expanded.json']
    if '--observe' in sys.argv:observe()
    verify()
