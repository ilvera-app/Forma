"""Exercise negative goals and signed evidence over separate trace and return receipts."""
from pathlib import Path
import sys,json,hashlib,itertools,copy
from collections import Counter
from dataclasses import replace
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
from releases import sha,load,put
from claims import Need,Support,Report,answer,tag,read
R=D.parent/'runtime'

def original_hash(v):
    return hashlib.sha256(json.dumps(v,ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def receive(record,trusted,scope,catalog,allow_closed):
    """The registered receipt is externally supplied. A read may lose its completeness guarantee."""
    if original_hash(record)!=trusted or record['scope']!=scope:return (),{}
    key=tag(scope)
    hits={q['key'] for q in record['events'] if q['returned'] is True}
    covered=record['coverage']if record['closed']is True and allow_closed else []
    values=tuple(Report(key,s,s in hits,trusted)for s in catalog if s in hits or s in covered)
    return values,{x.key:trusted for x in values}

def confute_all(count=4):
    states=0
    scope='capture'
    for signs in itertools.product((False,True),repeat=count):
        needs=tuple(Need(str(i),v)for i,v in enumerate(signs))
        for evidence in itertools.product(((),(True,),(False,),(True,False)),repeat=count):
            obs=tuple(Report(scope,str(i),v,'origin')for i,s in enumerate(evidence)for v in s)
            group={r.key:r.witness for r in obs}
            got=answer(scope,needs,obs,group)
            if any(len(s)>1 for s in evidence):expected='conflict'
            elif any(s and s[0]!=t for s,t in zip(evidence,signs)):expected='no'
            elif any(not s for s in evidence):expected='unknown'
            else:expected='yes'
            assert expected==got['satisfaction']
            assert len(got['requirements'])==count
            states+=1
    return states

def main():
    m=load(D/'returns.json')
    lock=load(D/'observation-lock.json')
    assert sha(D/'observation-lock.json')==m['program']and m['file']==sha(D/'raw'/'returns.json')
    assert lock['implementation']==sha(D/'loader_return.py')and lock['contract']==sha(D/'open.md')
    assert lock['source']==sha(R/'proposals.json')and lock['lineage']==sha(R/'lineage.json')
    data=load(D/'raw'/'returns.json')
    measurements=load(R/'proposals.json')['files']
    assert set(data)==set(measurements)==set(m['scope'])
    combined=Counter()
    logs={}
    for name,obj in data.items():
        path=R/'raw'/'actions'/(name+'.json')
        assert measurements[name]==sha(path)
        case=load(path)
        trace=case['trace']
        catalog=case['state']['catalog']
        scope=obj['scope']
        assert scope['case']==name and scope['revision']==case['state']['revision']
        assert scope['route']==trace['path']and scope['output']==trace['fingerprint']
        assert scope['reader']==lock['library']and scope['origin']==case['source']
        assert scope['generation']==case['state']['generation']
        assert obj['coverage']==catalog and not trace['unsupported']
        key=tag(scope)
        trust=m['scope'][name]
        assert original_hash(obj)==trust
        rows,reg=receive(obj,trust,scope,catalog,True)
        partial,weak=receive(obj,trust,scope,catalog,False)
        changed=copy.deepcopy(obj);changed['events']=[]
        assert not receive(changed,trust,scope,catalog,True)[0]
        combined['tampered_rejected']+=1
        for field in scope:
            moved=dict(scope,**{field:'other'})
            assert not receive(obj,trust,moved,catalog,True)[0]
            combined['wrong_scope_rejected']+=1
        logs[name]=dict(scope=scope,supports=[])
        truth=[]
        for j,s in enumerate(catalog):
            hit=s in case['state']['inputs']and trace['reads'].get('file|'+s)==case['state']['inputs'][s]
            truth.append(hit)
            present=s in case['state']['inputs']
            attempted=any(t['key']==s for t in obj['events'])
            success=any(t['key']==s and t['returned']for t in obj['events'])
            combined['successful']+=int(success)
            combined['available_but_not_returned']+=int(present and not success)
            combined['unsuccessful_attempt']+=int(attempted and not success)
            combined['not_present']+=int(not present)
            combined['divergent_trace']+=int(success!=hit)
            assert success==hit
            claim=rows[j]
            assert claim.name==s
            combined['files']+=1
            fake=replace(claim,value=not hit,witness='injected')
            aux={**reg,fake.key:'other-authorized-source'}
            for request in (True,False):
                need=[Need(s,request)]
                def ask(items=rows,register=reg,where=key):
                    return answer(where,need,items,register)['satisfaction']
                expected='yes'if hit==request else 'no'
                assert ask()==expected
                assert ask(rows*4)==ask(tuple(reversed(rows)))==expected
                assert len(read(key,rows*4,reg)[s].yes|read(key,rows*4,reg)[s].no)==1
                assert ask(rows,{})==ask(())==ask(where=tag([scope,'later']))=='unknown'
                assert ask(partial,weak)==(expected if hit else 'unknown')
                assert ask([replace(claim,value=not hit)])=='unknown'
                assert ask([*rows,fake],aux)==ask([fake,*rows],aux)=='conflict'
                assert ask([fake])=='unknown' and ask([fake],aux)!=expected
                combined['polar_questions']+=1
                combined['withheld_without_coverage']+=int(not hit)
                combined['would_be_wrong_if_entire_trust_false']+=1
                combined['conflicts']+=1
            logs[name]['supports'].append(dict(name=s,exists=present,attempted=attempted,
                original_trace=hit,completed_return=success,without_coverage=read(key,partial,weak).get(s,Support()).state,
                positive=read(key,rows,reg)[s].export(),negative=(~read(key,rows,reg)[s]).export()))
        # Every combination of desired outcomes. This still asks a structured question.
        assert truth
        for req in itertools.product((False,True),repeat=len(truth)):
            wants=tuple(Need(s,b)for s,b in zip(catalog,req))
            decision=answer(key,wants,rows,reg)
            assert (decision['satisfaction']=='yes')==(list(req)==truth)
            assert decision==answer(key,wants,reversed(rows),reg)
            assert answer(key,wants,(),reg)['satisfaction']=='unknown'
            combined['conjunctions']+=1
            combined['satisfied']+=int(decision['satisfaction']=='yes')
        combined['versions']+=1
    file=D/'raw'/'signed-supports.json'
    put(file,logs)
    result=dict(counts=combined,independent_truth_tables=confute_all(),kernel=sha(D.parent/'claims.py'),
                contract=sha(D/'open.md'),study=sha(D/'returns.json'),checks=sha(D/'open_test.py'),facts=sha(file),
                scope='loader return only',language=False,permissions=0)
    put(D/'open-check.json',result)
    print(result,flush=True)
if __name__=='__main__':
    assert __debug__
    main()
