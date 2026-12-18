"""Score only completed histories. Confirmation, agreement and record retention are distinct."""
from continuation import *
from audit_language import signed,old_signed,panels,scope,groups
from machine import SCOPE,CODE
import subprocess
def regression():
    children=[]
    for name,status in [('linked/recheck.py',0),('conditional/review.py',2)]:
        path=I/name
        result=subprocess.run([sys.executable,'-B',str(path)],cwd=path.parent,stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
        ensure(result.returncode==status,result.stdout[-900:])
        children.append(dict(program=name,digest=sha(path),exit_code=status))
    prior=load(I/'conditional/review.json')
    controls=load(I/'linked/controls.json')
    ensure(not prior['release'] and prior['controlled']['chapter3'] and controls['memory'],'old record')
    measured={k:{s:sum(group[s]for group in states.values())for s in ('valid','miss','wrong','withheld')}for k,states in controls['chapter2'].items()}
    for counts in measured.values():ensure(sum(counts.values())==240,'lost checks')
    result=dict(runs=children,chapter2=measured,controlled=prior['controlled'],sha=sha(I/'linked/controls.json'),
                inherited_blocks=prior['blocks'],release=False)
    put(ROOT/'prior-regression.json',result)
    print(result,flush=True)
def stream(db,history):
    ensure(db.head()==history['head'],'head mismatch')
    cursor=db.head()
    events=[]
    while cursor!=history['parent']:
        record=db.get(cursor,STREAM)
        ensure(db.parents[cursor]==record['previous'] and record['source']==stamp([record[k] for k in ('phase','scope','request')]),'reference')
        ensure(record['permission'] is None and not record['eligible'] and record['frozen']==history['context'],'entitlement or context')
        events.append(record)
        cursor=db.parents[cursor]
    ensure(len(events)==history['n'],'lost event')
    return list(reversed(events))
def comparisons(predict,expected):
    variants={k:[]for k in ('prior',*MODES,'union','common','majority')}
    error_records=[]
    counts=Counter()
    for i,(row,targets) in enumerate(zip(predict,expected,strict=True)):
        o=row['details']
        choices={k:set(v['edges'])for k,v in o['views'].items()}
        upper=set.union(*choices.values())
        lower=set.intersection(*choices.values())
        majority={k for k in upper if sum(k in x for x in choices.values())>=2}
        ensure(sorted(upper)==o['possible']and sorted(lower)==o['common'] and o['open'],'different dispute')
        counts['same']+=int(lower==upper)
        counts['same_wrong']+=int(lower==upper and sorted(upper)!=targets)
        counts['signed_disagreement']+=int(any('!'in x for x in upper-lower))
        counts['contradictions_in_union']+=int(bool(o['conflicts']))
        for k,r in dict(choices,union=upper,common=lower,majority=majority).items():variants[k].append(dict(direct=sorted(r)))
        if sorted(upper)!=targets or sorted(lower)!=targets:
            error_records.append(dict(index=i,source=row['source'],gold=targets,same=lower==upper,
                observed={k:sorted(v)for k,v in choices.items()},missing_all=sorted(set(targets)-upper),
                wrong_all=sorted(lower-set(targets))))
    scores={k:signed(v,expected)for k,v in variants.items()}
    return variants,scores,counts,error_records
def run():
    one,two=[load(ROOT/f'continuation-{t}.json') for t in ('first','repeat')]
    ensure(one['head']==two['head']and stamp(stamp_sources(MODES))==one['context']==two['context'],'replay mismatch')
    ensure(load(ROOT/'prior-regression.json')['sha']==sha(I/'linked/controls.json'),'controls mismatch')
    with tempfile.TemporaryDirectory()as tmp:
        file=Path(tmp)/'copy.sqlite'
        duplicate(CACHE/'review4.sqlite',file)
        with contextlib.closing(Checkpoints(file)) as db:
            events=stream(db,one)
            info=load(HISTORY/'joined.json')
            immutable=db.load(one['parent'],full=True)
            after=db.load(one['head'],full=True)
            ensure(after.pop(STREAM)==stamp(events[-1]) and immutable==after,'overwritten state')
            for ref in after.values():db.bytes(ref)
            anchor=db.get(info['root'],'intent4/state')
    inputs,grades=panels()
    series={k:[e for e in events if e['phase']==k]for k in ('ask','acts','partner','taste','pending study')}
    for k in ('ask','acts'):
        ensure([e['request']for e in series[k]]==inputs[k],'request discrepancy')
        ensure(all(e['scope']==['archived',k,j]for j,e in enumerate(series[k])),'cross-sample reuse')
    tags=[SCOPE.index(e['details']['scope'])for e in series['ask']]
    assert all(r['details']['code']==CODE[t]for r,t in zip(series['ask'],tags,strict=True))
    ensure(sha(CACHE/'open-intent.json')==load(ROOT/'open-intent.json')['audit'],'wrong forecast')
    prior=load(CACHE/'open-intent.json')['choices']['even_odds']
    ensure(tags==prior,'changed scope decisions')
    checks=scope(tags,grades['ask'],list(groups()))
    ensure(checks['summary']==load(ROOT/'open-intent.json')['scores']['even_odds']['summary'],'changed results')
    values,metrics,consensus,errors=comparisons(series['acts'],grades['acts'])
    parity={}
    for k in ('prior',*MODES):
        if k=='prior':baseline=old_signed(inputs['acts'],grades['acts'])
        else:
            file=CACHE/f'predictions-binder-{k}.json'
            ensure(sha(file)==load(ROOT/f'forecast-binder-{k}.json')['predictions'],'wrong frozen forecast')
            baseline=load(file)
        parity[k]=[j for j,(p,old)in enumerate(zip(values[k],baseline,strict=True)) if p['direct']!=sorted(old['direct'])]
    unresolved=[e['source']for e in series['acts'] if e['details']['open']]
    persona=set(tuple(e['scope'])for e in series['taste'])
    assert len(persona)==8 and len(unresolved)==552 and len(series['partner'])==144
    assert len(series['pending study'])==1 and series['pending study'][0]['details']['replies'] is None
    blocked=['new independent language cohort','verified blind craft, fit and preference judgments','raw action proposals lose requirements']
    if any(parity.values()):blocked.append('live and frozen proposals disagree')
    costs=[x['passes_cost']for x in (one,two)]
    if not all(costs):blocked.append('live time or memory')
    recommendation=info['example']
    inherited=load(I.parent/'memory/handoff.json')
    # The most recent controlled episode has its own affected people. Do not copy
    # its participant list into the launch project merely because it was last.
    ensure(anchor['project_brief']==inherited['brief']==recommendation['chosen'] and
           inherited['scope']==anchor['project_scope']==recommendation['direction_scope'],'mixed directions')
    ensure(anchor['hard']==[inherited['supplied_save_goal'],inherited['goal']],'changed hard objective')
    hold=dict(version=one['head'],goal_version=inherited['snapshot'],people=None,people_status='project participants unverified',
              hard=anchor['hard'],project=inherited['project'],origin=inherited['goal_origin'],
              unresolved=['affected people','human assessment of preview','independent interpretation'],
              direction=anchor['project_brief'],chosen=recommendation['chosen'],scope=recommendation['direction_scope'],
              recommendation=recommendation['recommendation'],evidence=recommendation['question'],artist_outcome=recommendation['artistic_outcome'],
              source=info['trace'][0]['decision'],user_intent_verified=False,review_scope='archived and controlled only',
              profiles=len(persona),outside_questions=unresolved,conditions=blocked,eligible=False,release=False,permission=None)
    put(CACHE/'candidate-only.json',hold)
    put(CACHE/'review4-errors.json',errors)
    assessment=dict(head=one['head'],repeat=two['head'],records=one['n'],cost_pass=costs,counts={k:len(v)for k,v in series.items()},
                parity=parity,receipt=checks['summary'],actions=metrics,consensus=consensus,
                source_preserved=len(unresolved),external_actions=0,errors=sha(CACHE/'review4-errors.json'),
                sources=one['context'],candidate_only=sha(CACHE/'candidate-only.json'),permission=None,blocks=blocked,release=False,
                grader=sha(Path(__file__)))
    put(ROOT/'replay-audit.json',assessment)
    print(assessment,flush=True)
    ensure(not any(parity.values()),'numerical drift')
if __name__=='__main__':
    assert __debug__
    {'prior':regression,'review':run}[sys.argv[1]]()
