"""Post-trial proposal audit. Freeze inferred questions before checking any label."""
from inquiry import issue, revise, make_contrasts, scope_contrasts
from recount import fetch,proposals,label_names,groups,key,log,D
from collections import Counter
import json,itertools


def prepare():
    saved=proposals()
    initial=fetch('signed-development.json')['rows']+fetch('native-predictions.json')['signed']+[
        dict(candidate=x) for x in fetch('cross-predictions.json')['older']]
    all_turns=[]
    for i,((names,f,text,_),r) in enumerate(zip(label_names(),initial,strict=True)):
        evidence=saved[key([names,f,text])]
        graphs=dict(original=evidence['previous']['proposal'],first=r['candidate']['proposal'],
                    revised=evidence['candidate']['proposal'])
        ctx=dict(project='signed',revision='saved',user='fixture',turn=str(i),names=names,focus=f,text=text)
        all_turns.append((ctx,graphs,issue(ctx,'signed',graphs)))
    for j,(group,rows) in enumerate(groups().items()):
        for i,(_,text) in enumerate(rows):
            codes=(saved[key([None,None,text])] if j<8 else log[i])['codes']
            ctx=dict(project=group,revision='saved',user='fixture',turn=str(i),text=text)
            all_turns.append((ctx,codes,issue(ctx,'receipt',codes)))
    return all_turns


def run():
    assert __debug__
    questions=prepare()
    path=D/'questions.json'
    path.write_text(json.dumps(questions,indent=1))
    recovered=json.loads(path.read_text())
    assert len(recovered)==1272
    signed=Counter()
    receipts=Counter()
    tests=Counter()
    for context,evidence,record in recovered:
        assert record==issue(context,record['kind'],evidence)
        assert not record['confirmed'] and record['permission'] is None
        state=record['state']
        for field in ('text','project','revision','turn','user'):
            altered={**context,field:'changed'}
            try:
                revise(record,altered,evidence,{})
            except ValueError:tests['stale_rejected']+=1
            else:raise AssertionError('stale evidence')
        unchanged=revise(record,context,evidence,{})
        assert unchanged['remaining']==state['options']
        for option in state['options']:
            if record['kind']=='signed':
                edges=state['graphs'][option]
                # Independent check of the panel by testing signed literals directly.
                answers={i:all((e.replace('!','') in q['plan'])==('!' not in e) for e in edges)
                         for i,q in enumerate(state['probes'])}
            else:
                answers={i:bool((option>>q['bit'])&1) for i,q in enumerate(state['probes'])}
            after=revise(record,context,evidence,answers)
            assert after['remaining']==[option] and not after['confirmed'] and after['permission'] is None
            tests['roundtrip_alternatives']+=1
    # Only now compare the saved proposed questions with the original signed sets.
    for i,(_,_,text,gold) in enumerate(label_names()):
        ctx,evidence,row=recovered[i]
        assert ctx['text']==text
        s=row['state']
        signed['total']+=1
        signed['target_restrictions']+=sum('!' in e for e in gold)
        signed['retained']+=sum('!' in e and e in s['restriction_sources'] for e in gold)
        signed['unsupported']+=sum(e not in gold for e in s['restriction_sources'])
        signed['unanimous']+=int(len(s['graphs'])==1)
        signed['wrong_unanimous']+=int(len(s['graphs'])==1 and sorted(gold)!=s['graphs'][0])
        signed['inconsistent']+=int(bool(s['inconsistent']))
        signed['question_count']+=len(s['probes'])
        signed['distinguishable']+=int(bool(s['probes']))
        signed['missing_full_target']+=int(sorted(gold) not in s['graphs'])
        signed['wrong_revised']+=int(set(gold)!=set(evidence['revised']))
        if set(gold)!=set(evidence['revised']):
            signed['wrong_flagged']+=int(len(s['graphs'])>1 or bool(s['inconsistent']))
            signed['witness_in_panel']+=int(any(
                all((e.replace('!','') in p['plan'])==('!' not in e) for e in gold)!=
                all((e.replace('!','') in p['plan'])==('!' not in e) for e in evidence['revised'])
                for p in s['probes']))
    for j,(_,group) in enumerate(groups().items()):
        for i,(tag,text) in enumerate(group):
            ctx,codes,row=recovered[552+j*80+i]
            assert ctx['text']==text
            state=row['state']
            receipts['total']+=1
            receipts['with_abstention']+=int(state['open'])
            receipts['any_disagreement']+=int(state['disputed'])
            receipts['blocked_or_disputed']+=int(state['open'] or state['disputed'])
            receipts['unclear_exposed']+=int(tag=='clarify' and state['open'])
            receipts['clear_needs_review']+=int(tag!='clarify' and (state['open'] or state['disputed']))
            receipts['unanimous_wrong']+=int(not state['open'] and not state['disputed'] and
                codes['joint-cross']!={'shared':15,'personal':3,'timed':1,'clarify':0}[tag])
    # Exhaust every triple among the 27 consistent three-effect rules.
    rules=[[str(j)+('!' if val<0 else '')+'task' for j,val in enumerate(v) if val]
           for v in itertools.product((-1,0,1),repeat=3)]
    for group in itertools.combinations(rules,3):
        q=make_contrasts(group)
        assert len(q['probes'])==2
        codes={tuple(k in p['compatible'] for p in q['probes']) for k in range(3)}
        assert len(codes)==3
        tests['distinct_triples']+=1
    for m in range(1,5):
        for subset in itertools.combinations((0,1,3,15),m):
            q=scope_contrasts(dict(enumerate(subset)))
            assert len({tuple(c in p['compatible'] for p in q['probes']) for c in q['options']})==len(q['options'])
            tests['receipt_subsets']+=1
    summary=dict(signed=signed,receipts=receipts,checks=tests,real_responses=0,release=False)
    print(summary)
    (D/'challenge.json').write_text(json.dumps(summary,indent=2))


if __name__=='__main__':run()
