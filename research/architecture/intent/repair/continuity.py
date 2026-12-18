"""Anonymous cross-episode replay. No changes to the earlier selector or Django project."""
from pathlib import Path
from collections import Counter
import json,sys,tempfile,shutil
D=Path(__file__).resolve().parent
S=D.parents[1]/'perception/transfer/selection'
sys.path.insert(0,str(S))
import bench
from select_inputs import infer,signatures,match
from observer import decide

def pattern(groups):
    return tuple(sorted(tuple(sorted(cols)) for cols in groups.values()))

def recover(other_patterns,groups):
    top=Counter(p for p in other_patterns if p).most_common()
    if not top or top[0][1]<2 or (len(top)>1 and top[1][1]==top[0][1]):return {}
    required=top[0][0]
    active={}
    for fields in required:
        matches=[g for g,v in groups.items() if tuple(sorted(v))==fields]
        if len(matches)!=1 or len(matches[0])!=1:return {}
        active[matches[0][0]]=list(fields)
    return active

def shape_of(groups,rows):
    observed=set().union(*groups.values())
    candidate={tuple(sorted(row)) for row in rows.values() if observed and observed<=set(row)}
    return next(iter(candidate)) if len(candidate)==1 else None

def conditional(history,signature,groups):
    compatible=[set(p) for shape,p in history if shape==signature and signature and p]
    if len(compatible)<2:return {}
    stable=tuple(sorted(set.intersection(*compatible)))
    return recover([stable,stable],groups) if stable else {}

def scoped_hits(mapping,signature,values,rows):
    # A missing or newly populated column is a change of evidence, not proof.
    # Never discard a possible duplicate silently.
    hits=match(mapping,values,rows,decide)
    if not hits or any(tuple(sorted(rows[k]))!=signature for k in hits):return []
    return sorted(hits)

def collect():
    sessions=[]
    evidence=[]
    class Tracked(dict):pass
    def capture(ask,width,policy,*args):
        if policy!='adaptive':return infer(ask,width,policy,*args)
        samples=[]
        def sample(bits):
            observed=ask(bits)
            samples.append(observed)
            return observed
        mapping,n=infer(sample,width,policy,*args)
        groups=signatures(samples)
        shapes={shape_of(groups,rows) for _,rows in samples}
        shape=next(iter(shapes)) if len(shapes)==1 else None
        sessions.append((groups,[],shape))
        evidence.append(witnesses(samples,shape))
        return Tracked(mapping),n
    def observe(mapping,values,rows,fn):
        if isinstance(mapping,Tracked):sessions[-1][1].append((values.copy(),rows))
        return match(mapping,values,rows,fn)
    bench.checked()
    before=bench.manifest(bench.S)
    with tempfile.TemporaryDirectory() as td:
        root=Path(td)/'app'
        shutil.copytree(bench.S,root,ignore=shutil.ignore_patterns('.git'))
        assert bench.manifest(root)==before
        bench.infer,bench.match=capture,observe
        try:trials=bench.exercise(root,Path(td)/'local.db')
        finally:bench.infer,bench.match=infer,match
    assert bench.manifest(bench.S)==before
    bench.checked()
    return sessions,trials,evidence

def witnesses(samples,shape):
    seen={}
    for fields,rows in samples:
        aligned=[r for r in rows.values() if tuple(sorted(r))==shape]
        if len(aligned)!=1:continue
        key=tuple(sorted(map(str,fields)))
        seen[key]=aligned[0]
    return seen

def repeatable(past,shape,groups,observed):
    # A missing correspondence alone cannot justify forgetting a participant.
    # Search for independent variation in repeated unbound observations.
    records=[(set(p),w) for s,p,w in past if shape and s==shape and p]
    if len(records)<2:return {}
    required=set.union(*(p for p,w in records))
    for cols in tuple(required):
        support={}
        for p,w in records:
            if cols in p:continue
            for key,row in w.items():
                support.setdefault(key,set()).add(tuple(row[c] for c in cols))
        if sum(len(v)>=2 for v in support.values())>=2:
            if cols not in pattern(groups) and len({tuple(row[c] for c in cols) for row in observed.values()})<2:
                return {}
            required.remove(cols)
    return recover([tuple(sorted(required))]*2,groups) if required else {}

def replay_witnesses(sessions,history,evidence,trials):
    results={}
    for mode in ('held out','past only','missing majority','missing only','same shape','same shape plus history'):
        c=Counter(valid=0,miss=0,wrong=0,withheld=0)
        for i,((groups,obs,shape),trial) in enumerate(zip(sessions,trials)):
            indices=[j for j in range(len(history)) if j!=i]
            if mode=='past only':indices=list(range(i))
            if mode=='missing majority':indices=[j for j in indices if j<3 or trials[j]['regime']=='missing']
            if mode=='missing only':indices=[j for j in indices if trials[j]['regime']=='missing']
            past=[(sessions[j][2],history[j],evidence[j]) for j in indices]
            candidates=[(groups,past)]
            if mode.startswith('same shape'):
                if trial['regime']!='ordinary':continue
                candidates=[]
                for drop in groups:
                    rem={g:v for g,v in groups.items() if g!=drop}
                    fault=[(shape,history[i],evidence[i])]*2+[(shape,pattern(rem),evidence[i])]*3
                    candidates.append((rem,fault+(past if mode.endswith('history') else [])))
            for available,mem in candidates:
                mapping=repeatable(mem,shape,available,evidence[i])
                for (values,rows),t in zip(obs,trial['tests']):
                    hits=scoped_hits(mapping,shape,values,rows)
                    if len(hits)==1:c['valid' if t['eligible'] and hits==t['native'] else 'wrong']+=1
                    else:c['miss' if t['eligible'] else 'withheld']+=1
        results[mode]=dict(c)
    return results

def stress(sessions,trials,history):
    # Post-trial adversarial histories. Regime labels are only used by the experimenter
    # to construct the distribution shift. The recovery function sees only patterns.
    def patterns(label):
        return [p for p,t in zip(history,trials) if t['regime']==label]
    anchor=patterns('ordinary')[:2]
    missing=patterns('missing')
    assert len(set(anchor))==1 and len(set(missing))==1
    scores={}
    for mode in ('past only','missing majority','pinned complete','pinned incomplete'):
        c=Counter(valid=0,miss=0,wrong=0,withheld=0)
        for i,((groups,obs,shape),trial) in enumerate(zip(sessions,trials)):
            if mode=='past only':mem=history[:i]
            elif mode=='missing majority':mem=anchor+missing
            elif mode=='pinned complete':mem=anchor
            else:mem=missing[:2]
            mapping=recover(mem,groups)
            for (values,rows),t in zip(obs,trial['tests']):
                hits=sorted(match(mapping,values,rows,decide))
                if len(hits)==1:c['valid' if t['eligible'] and hits==t['native'] else 'wrong']+=1
                else:c['miss' if t['eligible'] else 'withheld']+=1
        scores[mode]=dict(c)
    for mode in ('conditional held out','conditional past','conditional missing majority','conditional missing only'):
        c=Counter(valid=0,miss=0,wrong=0,withheld=0)
        for i,((groups,obs,shape),trial) in enumerate(zip(sessions,trials)):
            indices=[j for j in range(len(history)) if j!=i]
            if mode=='conditional past':indices=list(range(i))
            if mode=='conditional missing majority':indices=[j for j in indices if j<3 or trials[j]['regime']=='missing']
            if mode=='conditional missing only':indices=[j for j in indices if trials[j]['regime']=='missing']
            mapping=conditional([(sessions[j][2],history[j]) for j in indices],shape,groups)
            for (values,rows),t in zip(obs,trial['tests']):
                hits=scoped_hits(mapping,shape,values,rows)
                if len(hits)==1:c['valid' if t['eligible'] and hits==t['native'] else 'wrong']+=1
                else:c['miss' if t['eligible'] else 'withheld']+=1
        scores[mode]=dict(c)
    return scores

def same_shape(sessions,trials,history):
    # One formerly varying control has gone constant. Column names and types still match.
    # No field names or target positions are provided. Rotate the omission through every group.
    scores={}
    for mode in ('intersection','retain unresolved'):
        count=Counter(valid=0,wrong=0,miss=0,withheld=0)
        for i,((groups,obs,shape),trial) in enumerate(zip(sessions,trials)):
            if trial['regime']!='ordinary':continue
            for dropped in groups:
                available={g:v for g,v in groups.items() if g!=dropped}
                partial=pattern(available)
                past=[(shape,history[i])]*2+[(shape,partial)]*3
                mapping=conditional(past,shape,available)
                if mode=='retain unresolved':
                    mapping=strict(past,shape,available)
                for (values,rows),t in zip(obs,trial['tests']):
                    hits=scoped_hits(mapping,shape,values,rows)
                    if len(hits)==1:count['valid' if t['eligible'] and hits==t['native'] else 'wrong']+=1
                    else:count['miss' if t['eligible'] else 'withheld']+=1
        scores[mode]=dict(count)
    return scores

def strict(history,shape,groups):
    compatible=[set(p) for s,p in history if s==shape and shape and p]
    if len(compatible)<2:return {}
    required=tuple(sorted(set.union(*compatible)))
    return recover([required,required],groups)

def strict_baseline(sessions,trials,history):
    c=Counter(valid=0,wrong=0,miss=0,withheld=0)
    for i,((groups,obs,shape),trial) in enumerate(zip(sessions,trials)):
        past=[(sessions[j][2],p) for j,p in enumerate(history) if j!=i]
        mapping=strict(past,shape,groups)
        for (values,rows),t in zip(obs,trial['tests']):
            hits=scoped_hits(mapping,shape,values,rows)
            if len(hits)==1:c['valid' if t['eligible'] and hits==t['native'] else 'wrong']+=1
            else:c['miss' if t['eligible'] else 'withheld']+=1
    return dict(c)

def run():
    sessions,trials,evidence=collect()
    history=[pattern(groups) for groups,_,_ in sessions]
    result=[]
    assert len(history)==24
    for i,(groups,observed,shape) in enumerate(sessions):
        mem=history[:i]+history[i+1:]
        known=recover(mem,groups)
        assert not recover(mem,{g:{'lost'+k for k in cols} for g,cols in groups.items()})
        assert not recover([(('a',),),(('b',),)]*3,{(0,):{'a'},(1,):{'b'}})
        hits=[sorted(match(known,values,rows,decide)) for values,rows in observed]
        result.append(dict(bound=len(known),hits=hits))
    # Only now open outcomes. The supplied reference and grading labels never enter recover().
    archived=json.loads((S/'runs.json').read_text())
    scores={}
    for actual,prior,replay in zip(trials,archived,result,strict=True):
        group=actual['regime']
        assert len(actual['tests'])==10
        for t,old,hits in zip(actual['tests'],prior['tests'],replay['hits'],strict=True):
            for field in ('case','eligible','native'):assert t[field]==old[field]
            assert t['predictions']['adaptive']==old['predictions']['adaptive']
            for name,p in [('isolated',t['predictions']['adaptive']),('memory',hits)]:
                c=scores.setdefault(name,{}).setdefault(group,Counter(valid=0,miss=0,wrong=0,withheld=0))
                if len(p)==1:c['valid' if t['eligible'] and p==t['native'] else 'wrong']+=1
                else:c['miss' if t['eligible'] else 'withheld']+=1
    print(json.dumps(scores))
    shifted=stress(sessions,trials,history)
    print(shifted)
    constant=same_shape(sessions,trials,history)
    strict_scores=strict_baseline(sessions,trials,history)
    print(constant,strict_scores)
    repeated=replay_witnesses(sessions,history,evidence,trials)
    print(repeated)
    (D/'continuity.json').write_text(json.dumps(dict(scores=scores,stress=shifted,repeated=repeated,
        constant=constant,strict=strict_scores,records=result),indent=2)+'\n')

if __name__=='__main__':run()
